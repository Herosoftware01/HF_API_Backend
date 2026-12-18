from collections import Counter
from datetime import datetime
import re

from django.db import transaction
from django.db.models import Count, Q
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt

from .models import (
    Bundlereport,
    MasTopbottom,
    MasUnit,
    Msizes,
    TrsCdelPcs1,
    TrsCdelPcs21,
    TrsMcutstickerprod,
)

SYSTEM_START_DATE = datetime(2026, 10, 1, 0, 0, 0)


# ==============================================================================
# Helper Functions
# ==============================================================================

def resolve_unit(raw_value):
    if raw_value is None:
        raise ValueError("Unit ID is required")

    val_str = str(raw_value).strip()
    if not val_str:
        raise ValueError("Unit ID is required")

    unit = MasUnit.objects.using("main").filter(unitname__iexact=val_str).first()
    if not unit and val_str.isdigit():
        unit = MasUnit.objects.using("main").filter(unitcode=int(val_str)).first()

    if not unit:
        num_part = re.sub(r"[^\d]", "", val_str)
        if num_part:
            unit = MasUnit.objects.using("main").filter(unitcode=int(num_part)).first()

    if not unit:
        if val_str.isdigit():
            return None, int(val_str), val_str
        raise ValueError(f"Unit could not be resolved from identifier: {raw_value}")

    return unit, unit.unitcode, unit.unitname


class BundleError(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status

    def response(self):
        return JsonResponse({"status": "error", "message": str(self)}, status=self.status)


def _get_bundle_context(mbundid, post):
    """Resolve the master, its delivery challan and its assigned unit before any write."""
    try:
        master = TrsCdelPcs21.objects.using("demo").get(mbundid=mbundid)
    except TrsCdelPcs21.DoesNotExist:
        raise BundleError("Master bundle not found.", 404)
    except TrsCdelPcs21.MultipleObjectsReturned:
        raise BundleError("Multiple records match this master bundle. Check PCS21.", 409)
    except (ValueError, TypeError, OverflowError):
        raise BundleError("Invalid master bundle ID.")

    if master.id is None:
        raise BundleError("The master bundle has no DC reference.", 409)
    try:
        dc = TrsCdelPcs1.objects.using("demo").get(id=master.id)
    except TrsCdelPcs1.DoesNotExist:
        raise BundleError("The master bundle has no matching PCS1 record.", 409)
    except TrsCdelPcs1.MultipleObjectsReturned:
        raise BundleError("Multiple PCS1 records match this master bundle.", 409)

    code = str(dc.unitid).strip()
    if not re.fullmatch(r"[0-9]+", code):
        raise BundleError("PCS1 has no valid unit code. Correct the DC before scanning.", 409)
    try:
        unit = MasUnit.objects.using("main").get(unitcode=code)
    except MasUnit.DoesNotExist:
        raise BundleError("The PCS1 unit code is missing from MasUnit.", 409)
    except MasUnit.MultipleObjectsReturned:
        raise BundleError("The PCS1 unit code is duplicated in MasUnit.", 409)

    # Older clients may send a unit name or use the approval form's field name.
    # Neither form is allowed to override the assigned unit.
    for raw in post.getlist("unit_id") + post.getlist("unitid"):
        value = raw.strip()
        if not value:
            continue
        if re.fullmatch(r"[0-9]+", value):
            matches = value.lstrip("0") == code.lstrip("0")
        else:
            matches = (
                value.casefold() not in {"null", "undefined", "none"}
                and value.casefold() == str(unit.unitname or "").strip().casefold()
            )
        if not matches:
            raise BundleError("Unit does not match the assigned DC. Reload the correct unit.", 409)
    return master, dc, unit


def _bundle_stickers(master):
    """Prefer the exact master ID. Allow a DC key only if it identifies one master."""
    stickers = TrsMcutstickerprod.objects.using("demo")
    direct = stickers.filter(mbud=master.mbundid)
    if direct.exists() or master.id is None or str(master.id) == str(master.mbundid):
        return direct

    masters = TrsCdelPcs21.objects.using("demo")
    if masters.filter(id=master.id).exclude(mbundid=master.mbundid).exists():
        return direct
    if masters.filter(mbundid=master.id).exists():
        return direct
    return stickers.filter(mbud=master.id)


# ==============================================================================
# Views
# ==============================================================================

@csrf_exempt
def bundle_home(request):
    unapproved_pcs21 = list(
        TrsCdelPcs21.objects.using("demo")
        .filter(mbappr=0)
        .values("id", "mbundid")
    )
    dc_ids = list({p["id"] for p in unapproved_pcs21})

    pcs1_qs = list(
        TrsCdelPcs1.objects.using("demo")
        .filter(id__in=dc_ids, dt__gte=SYSTEM_START_DATE)
        .values("id", "unitid")
    )
    pcs1_map = {row["id"]: row["unitid"] for row in pcs1_qs}

    all_units = list(MasUnit.objects.using("main").values("unitcode", "unitname"))
    unit_map = {u["unitcode"]: u["unitname"] for u in all_units}

    master_counter = Counter()
    for p21 in unapproved_pcs21:
        unitcode = pcs1_map.get(p21["id"])
        unitname = unit_map.get(unitcode)
        if unitname:
            master_counter[unitname] += 1

    pending_counter = Counter()
    pending_reports = Bundlereport.objects.using("app").filter(
        scan=0, 
        s_date__gte=SYSTEM_START_DATE
    ).values("mbundle_id", "unit_id")

    for report in pending_reports:
        mbund_id = report["mbundle_id"]
        unit_key = report["unit_id"]

        try:
            target_unit_name = unit_map.get(int(unit_key), str(unit_key))
        except (ValueError, TypeError):
            target_unit_name = str(unit_key)

        master = TrsCdelPcs21.objects.using("demo").filter(mbundid=mbund_id).first()
        if not master:
            continue
        child_pending = _bundle_stickers(master).filter(
            Q(scan="0") | Q(scan__isnull=True) | Q(unit_id__isnull=True)
        ).count()
        if child_pending > 0:
            pending_counter[target_unit_name] += child_pending

    all_unit_names = sorted(list(set(unit_map.values())))
    response_data = []
    for uname in all_unit_names:
        m_count = master_counter.get(uname, 0)
        p_count = pending_counter.get(uname, 0)
        response_data.append({
            "unit_name": uname,
            "master_bundle_count": m_count,
            "pending_child_bundle_count": p_count,
            "detail_url": f"/bundle_tracking/allocate_unit/{uname}/"
        })

    return JsonResponse({
        "status": True,
        "count": len(response_data),
        "data": response_data
    })


@csrf_exempt
def allocate_unit(request, unitname=None):
    raw_unit = unitname or request.GET.get("unit_name")
    try:
        unit, unit_code, unit_name = resolve_unit(raw_unit)
    except ValueError as e:
        return JsonResponse({"status": False, "message": str(e)}, status=400)

    pcs21_qs = TrsCdelPcs21.objects.using("demo").filter(mbappr=0)
    mbundid_filter = request.GET.get("mbundid")
    if mbundid_filter:
        pcs21_qs = pcs21_qs.filter(mbundid=mbundid_filter)

    pcs21_rows = list(pcs21_qs.values("id", "mbundid", "mbappr"))
    dc_ids = [p["id"] for p in pcs21_rows]

    pcs1_rows = list(
        TrsCdelPcs1.objects.using("demo")
        .filter(id__in=dc_ids, unitid=unit_code, dt__gte=SYSTEM_START_DATE)
        .values("id", "dt", "unitid", "jobno", "tbid", "totbdl", "totpcs", "del_remarks")
    )
    pcs1_map = {row["id"]: row for row in pcs1_rows}

    tbids = {r["tbid"] for r in pcs1_rows if r.get("tbid")}
    topbottom_map = dict(
        MasTopbottom.objects.using("main")
        .filter(topbottom_id__in=tbids)
        .values_list("topbottom_id", "topbottom_des")
    )

    records = []
    for p21 in pcs21_rows:
        p1 = pcs1_map.get(p21["id"])
        if not p1:
            continue

        records.append({
            "id": p21["id"],
            "mbundid": p21["mbundid"],
            "mbappr": p21["mbappr"],
            "dt": p1.get("dt"),
            "unitid": p1.get("unitid"),
            "jobno": p1.get("jobno"),
            "tbid": topbottom_map.get(p1.get("tbid")),
            "totbdl": p1.get("totbdl"),
            "totpcs": p1.get("totpcs"),
            "del_remarks": p1.get("del_remarks"),
        })

    dc_counts = Counter(r["id"] for r in records)

    return JsonResponse({
        "status": True,
        "unitname": unit_name,
        "unitid": unit_code,
        "count": len(records),
        "total_dc": len(dc_counts),
        "records": records,
        "dc_counts": dict(dc_counts)
    })


@csrf_exempt
def approve_bundle(request):
    """
    Receives Master Bundle barcode into unit:
    1. Validates that the bundle belongs to the given unit code.
    2. Updates TrsCdelPcs21.mbappr = 1.
    3. Resets child stickers in TrsMcutstickerprod to scan = '0' so they require scanning!
    4. Creates Bundlereport entry with scan = 0.
    """
    if request.method != "POST":
        return JsonResponse({"status": "error", "message": "POST method required"}, status=405)

    mbundid = request.POST.get("mbundid", "").strip()
    if not mbundid or not any(request.POST.get(k, "").strip() for k in ("unitid", "unit_id")):
        return JsonResponse({"status": "error", "message": "mbundid and unitid are required"}, status=400)

    try:
        pcs21, pcs1, unit = _get_bundle_context(mbundid, request.POST)
    except BundleError as exc:
        return exc.response()

    if pcs21.mbappr == 1:
        return JsonResponse({
            "status": "warning",
            "message": f"Bundle {mbundid} is already approved"
        }, status=200)

    # Pending stickers receive the unit when they are scanned.
    with transaction.atomic(using="demo"):
        pcs21.mbappr = 1
        pcs21.save(using="demo", update_fields=["mbappr"])
        _bundle_stickers(pcs21).update(scan="0")

    # Create tracking row in Bundlereport
    Bundlereport.objects.using("app").create(
        s_date=timezone.now(),
        job_no=pcs1.jobno,
        unit_id=str(unit.unitcode),
        mbundle_id=str(pcs21.mbundid),
        tb_name=str(pcs1.tbid),
        total_bundles=pcs1.totbdl,
        pcs_count=pcs1.totpcs,
        r_date=None,
        scan=0  # Must be 0
    )

    return JsonResponse({"status": "success", "message": f"Bundle {mbundid} approved successfully"})


def sub_bundle_report(request, unit_id):
    """
    Returns pending master bundles for sub-bundle scanning.
    ONLY bundles with scan=0 are returned.
    Does NOT auto-update unit_bundlereport to scan=1.
    """
    try:
        unit, unit_code, unit_name = resolve_unit(unit_id)
    except ValueError as e:
        return JsonResponse({"status": False, "message": str(e)}, status=400)

    bundles_qs = Bundlereport.objects.using("app").filter(
        Q(unit_id=str(unit_code)) | Q(unit_id=unit_name),
        scan=0,
        s_date__gte=SYSTEM_START_DATE
    ).order_by("-s_date")

    bundle_data = []
    for bundle in bundles_qs:
        bundle_data.append({
            "id": bundle.id,
            "unit_id": str(bundle.unit_id),
            "mbundle_id": bundle.mbundle_id,
            "bundle_no": bundle.mbundle_id,
            "job_no": bundle.job_no,
            "tb_name": bundle.tb_name,
            "total_bundles": bundle.total_bundles,
            "pcs_count": bundle.pcs_count,
            "scan": int(bundle.scan or 0),
            "S_date": bundle.s_date.strftime("%Y-%m-%d %H:%M:%S") if bundle.s_date else None,
        })

    return JsonResponse({
        "status": True,
        "unit_id": unit_code,
        "unit_name": unit_name,
        "count": len(bundle_data),
        "bundles": bundle_data
    })


@csrf_exempt
def fetch_bundle_details(request):
    if request.method != "POST":
        return JsonResponse({"status": "error", "message": "POST required"}, status=405)

    clean_mbundid = request.POST.get("mbundid", "").strip()
    if not clean_mbundid:
        return JsonResponse({"status": "error", "message": "mbundid is required"}, status=400)

    try:
        master, _, unit = _get_bundle_context(clean_mbundid, request.POST)
    except BundleError as exc:
        return exc.response()

    data = list(_bundle_stickers(master).values(
        "bund_id", "sizid", "lotno", "bdl", "pc", "comboclr", "bundid", "scan", "unit_id"
    ))
    if not data:
        return JsonResponse({
            "status": "error",
            "message": f"No child stickers could be linked safely to master {clean_mbundid}."
        }, status=404)

    size_ids = {row["sizid"] for row in data if row.get("sizid") is not None}
    size_names = dict(
        Msizes.objects.using("test")
        .filter(id__in=size_ids)
        .values_list("id", "name")
    )

    for row in data:
        row["sizname"] = size_names.get(row["sizid"], str(row.get("sizid", "")))
        # A legacy scan with a missing unit must remain available for a new scan.
        row["scan"] = int(
            str(row["scan"]).strip() in ("1", "True")
            and str(row["unit_id"]).strip() == str(unit.unitcode)
        )

    return JsonResponse({
        "status": "success",
        "mbundid": clean_mbundid,
        "unit_id": unit.unitcode,
        "rows": data
    })


def _write_child_scan(children, barcode, unit_code):
    """Update exactly one sticker. Roll back duplicate matches on the demo DB."""
    # Prefer the stored barcode. Some scanners omit the final zero or the ~0 suffix.
    if barcode.endswith("~0"):
        alternatives = [barcode[:-1], barcode[:-2]]
    elif barcode.endswith("~"):
        alternatives = [barcode + "0"]
    else:
        alternatives = [barcode + "~0"]

    with transaction.atomic(using="demo"):
        matched = children.filter(bundid=barcode)
        updated = matched.update(scan="1", unit_id=unit_code)
        if updated == 0:
            matched = children.filter(bundid__in=[v for v in alternatives if v])
            updated = matched.update(scan="1", unit_id=unit_code)
        if updated == 0:
            raise BundleError("Child barcode not found under the selected master.", 404)
        if updated != 1:
            raise BundleError("More than one sticker matched. Scan cancelled.", 409)
        if not matched.filter(scan="1", unit_id=unit_code).exists():
            raise BundleError("The database did not retain the scan and unit. Scan rolled back.", 409)


@csrf_exempt
def update_child_bundle_scan(request):
    if request.method != "POST":
        return JsonResponse({"status": "error", "message": "POST required"}, status=405)

    barcode = request.POST.get("bundid", "").strip()
    mbundid = request.POST.get("mbundid", "").strip()
    if not barcode or not mbundid:
        return JsonResponse({"status": "error", "message": "bundid and mbundid required"}, status=400)

    try:
        master, _, unit = _get_bundle_context(mbundid, request.POST)
        children = _bundle_stickers(master)
        _write_child_scan(children, barcode, unit.unitcode)
    except BundleError as exc:
        return exc.response()

    counts = children.aggregate(
        total=Count("mbud"),
        scanned=Count("mbud", filter=Q(scan="1", unit_id=unit.unitcode)),
    )
    total_count, scanned_count = counts["total"], counts["scanned"]
    all_done = total_count > 0 and total_count == scanned_count

    if all_done:
        # Only close pending reports for this master and this unit. The report DB
        # is separate, so keep completion idempotent for a retry.
        report_units = [str(unit.unitcode)]
        if unit.unitname:
            report_units.append(unit.unitname)
        Bundlereport.objects.using("app").filter(
            mbundle_id=str(master.mbundid), unit_id__in=report_units, scan=0
        ).update(scan=1, unit_id=str(unit.unitcode), r_date=timezone.now().date())

    return JsonResponse({
        "status": "success",
        "all_done": all_done,
        "total": total_count,
        "scanned": scanned_count,
        "unit_id": unit.unitcode,
    })
