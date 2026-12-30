import datetime
import json
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from .models import VueAccPodetails, VueAccPodetails1, TrsGatemoduleInward,Lotsticker, Accessories_Inward,Accessories_Inward_Batch,Accessories_Inward_Details,Accessories_Inward_Batch_Details_Master,Accessories_Wasteage_Master
from django.views.decorators.csrf import csrf_exempt
from django.db import transaction
from django.utils.dateparse import parse_datetime,parse_date
from decimal import Decimal
from django.views.decorators.http import require_http_methods
from django.shortcuts import get_object_or_404
from decimal import Decimal, InvalidOperation

from django.core.exceptions import ValidationError


def parse_dt_or_date(value):
    if not value:
        return None
    dt = parse_datetime(value)
    if dt:
        return dt
    d = parse_date(value)
    if d:
        return datetime.combine(d, datetime.min.time())  # use `return d` if podate is a DateField
    return None


def po_details(request):
    companyid = request.GET.get('companyid')
    year = request.GET.get('year')
    no = request.GET.get('no')

    purchase = VueAccPodetails.objects.using('test').all()
    taxdetails = VueAccPodetails1.objects.using('test').all()

    if companyid:
        purchase = purchase.filter(companyid=companyid)
        taxdetails = taxdetails.filter(companyid=companyid)

    if year:
        purchase = purchase.filter(year=year)
        taxdetails = taxdetails.filter(year=year)

    if no:
        purchase = purchase.filter(no=no)
        taxdetails = taxdetails.filter(no=no)

    data = {
        "podetails": list(purchase.values()),
        "taxdetails": list(taxdetails.values()),
    }

    return JsonResponse(data, safe=False)

@csrf_exempt
def GatemoduleInward(request):

    if request.method == 'GET':

        qr = request.GET.get('qr')
        queryset = TrsGatemoduleInward.objects.using('demo').all()

        if qr:
            queryset = queryset.filter(qr=qr)

        data = list(queryset.values())
        return JsonResponse(data, safe=False)

    elif request.method == 'POST':

        data = json.loads(request.body)
        id = data.get('qr')

        exists = (
            TrsGatemoduleInward.objects.using('demo')
            .filter(qr=id).exists()
        )

        if exists:
            return JsonResponse(
                {'message': 'Record already exists.'},
                status=400
            )

        if not exists:

            TrsGatemoduleInward.objects.using('demo').create(
                module=data.get('module'),
                qr=id,
                companyid=data.get('companyid'),
                year=data.get('year'),
                no=data.get('no'),
                date=data.get('date'),
                jobno=data.get('jobno'),
                suppliername=data.get('suppliername'),
                descr=data.get('descr'),
                rls_bdls=data.get('rls_bdls'),
                kg=data.get('kg'),
                mtrs=data.get('mtrs'),
                verify=data.get('verify'),
                prepered=data.get('prepered'),
                fhero=data.get('fhero')
            )
            return JsonResponse(
                {'message': 'Record created successfully.'}, 
                status=201
            )


def lotsticker(request):

    if request.method == "GET":
        stck = Lotsticker.objects.using('demo').all()

        data = list(stck.values())

    return JsonResponse(
        data,
        safe=False
    )


def acc_po_details(request):
    pono = (request.GET.get("pono") or "").strip()
    year = (request.GET.get("year") or "").strip()
    orderno = (request.GET.get("orderno") or "").strip()
    styleno = (request.GET.get("styleno") or "").strip()
    supplier = (request.GET.get("supplier") or "").strip()
    supplierid = (request.GET.get("supplierid") or "").strip()
    name = (request.GET.get("name") or "").strip()
    grpname = (request.GET.get("grpname") or "").strip()
    accname = (request.GET.get("accname") or "").strip()

    queryset = VueAccPodetails.objects.using("test").all()

    if supplierid and not supplierid.isdecimal():
        return JsonResponse({
            "status": False,
            "message": "Invalid Supplier ID",
            "data": [],
        }, status=400)

    if pono and not pono.isdecimal():
        return JsonResponse({
            "status": False,
            "message": "Invalid PO No",
            "data": [],
        }, status=400)

    # 1. DETAIL MODE
    if any([pono, year, orderno, styleno, supplier, supplierid, name, grpname, accname]):
        if pono:
            queryset = queryset.filter(pono=pono)
        if year:
            queryset = queryset.filter(year=year)
        if orderno:
            queryset = queryset.filter(orderno=orderno)
        if styleno:
            queryset = queryset.filter(styleno=styleno)
        if supplierid:
            queryset = queryset.filter(suuplierid=supplierid)
        if supplier:
            queryset = queryset.filter(supplier=supplier)
        if name:
            queryset = queryset.filter(name=name)
        if grpname:
            queryset = queryset.filter(grpname=grpname)
        if accname:
            queryset = queryset.filter(accname=accname)

        data = list(queryset.values())

        for row in data:
            for field in ["date", "duedate"]:
                value = row.get(field)
                row[field] = (
                    value.strftime("%d-%m-%Y")
                    if value and hasattr(value, "strftime")
                    else value
                )
            if "supplierid" not in row and "suuplierid" in row:
                row["supplierid"] = row["suuplierid"]
            if row.get("grpname") is not None:
                row["grpname"] = str(row["grpname"]).strip()
            if row.get("accname") is not None:
                row["accname"] = str(row["accname"]).strip()

        return JsonResponse({
            "status": True,
            "message": "Success",
            "count": len(data),
            "data": data,
        })

    # 2. OPTIONS MODE
    option_fields = (
        "pono",
        "year",
        "no",
        "date",
        "duedate",
        "orderno",
        "styleno",
        "suuplierid",
        "supplier",
        "name",
        "grpname",
        "accname",
    )

    po_options = (
        queryset.values(*option_fields)
        .distinct()
        .order_by("-year", "-pono")
    )

    data = []
    seen = set()

    for opt in po_options:
        po_val = str(opt.get("pono") or "").strip()
        year_val = str(opt.get("year") or "").strip()
        order_val = str(opt.get("orderno") or "").strip()
        supplier_val = str(opt.get("supplier") or "").strip()
        name_val = str(opt.get("name") or "").strip()
        grpname_val = str(opt.get("grpname") or "").strip()
        accname_val = str(opt.get("accname") or "").strip()
        supplierid_val = opt.get("suuplierid")

        # Keep distinct PO + grpname + accname combinations
        key = (
            po_val,
            year_val,
            order_val,
            supplierid_val,
            supplier_val,
            grpname_val,
            accname_val,
        )

        if key in seen:
            continue

        seen.add(key)

        raw_date = opt.get("date")
        raw_due = opt.get("duedate")

        date_str = (
            raw_date.strftime("%d-%m-%Y")
            if raw_date and hasattr(raw_date, "strftime")
            else (raw_date or "-")
        )

        due_str = (
            raw_due.strftime("%d-%m-%Y")
            if raw_due and hasattr(raw_due, "strftime")
            else (raw_due or "-")
        )

        data.append({
            "pono": po_val,
            "year": year_val,
            "no": str(opt.get("no") or "").strip(),
            "date": date_str,
            "duedate": due_str,
            "orderno": order_val,
            "styleno": str(opt.get("styleno") or "").strip(),
            "supplierid": supplierid_val,
            "supplier": supplier_val,
            "name": name_val,
            "grpname": grpname_val,
            "accname": accname_val,
        })

    return JsonResponse({
        "status": True,
        "message": "Success",
        "count": len(data),
        "data": data,
    })


def serialize_inward(header):
    """Helper to convert a 3-level model instance into a Python dict."""
    details_qs = Accessories_Inward_Details.objects.filter(sl=header).prefetch_related('batches')
    details_list = []

    for d in details_qs:
        batches_list = [
            {
                "sl": b.sl,
                "inwarddate": b.inwarddate.isoformat() if b.inwarddate else None,
                "pono": b.pono,
                "batchno": b.batchno,
                "batchwgt": str(b.batchwgt),
                "batchqty": str(b.batchqty),
            }
            for b in d.batches.all()
        ]
        details_list.append({
            "id": d.id,
            "accgorup": d.accgorup,
            "itemdescr": d.itemdescr,
            "color": d.color,
            "size": d.size,
            "poqty": str(d.poqty),
            "uom": d.uom,
            "previousinwardqty": str(d.previousinwardqty),
            "balnceqty": str(d.balnceqty),
            "inwardwgt": str(d.inwardwgt),
            "inwardqty": str(d.inwardqty),
            "total_batch": str(d.total_batch),
            "batches": batches_list,
        })

    return {
        "sl": header.sl,
        "inwardno": header.inwardno,
        "inwarddate": header.inwarddate.isoformat() if header.inwarddate else None,
        "jonno": header.jonno,
        "pono": header.pono,
        "podate": header.podate.isoformat() if header.podate else None,
        "poyear": header.poyear,
        "dcref": header.dcref,
        "dcdate": header.dcdate.isoformat() if header.dcdate else None,
        "suppliername": header.suppliername,
        "details": details_list,
    }


def validate_duplicates(data, exclude_sl=None):
    """
    Checks for:
    1. Duplicate inwardno in the database.
    2. Duplicate (accgorup, itemdescr, color, size) within the payload's details.
    3. Duplicate batchno within the same detail item.
    """
    inwardno = data.get("inwardno")
    if inwardno is None:
        return "inwardno is required."

    # 1. Header duplicate check
    qs = Accessories_Inward.objects.filter(inwardno=inwardno)
    if exclude_sl is not None:
        qs = qs.exclude(sl=exclude_sl)
    if qs.exists():
        return f"Duplicate inwardno: {inwardno} already exists."

    # 2. Detail & Batch duplicate checks inside payload
    seen_details = set()
    for idx, d in enumerate(data.get("details", []), start=1):
        detail_key = (
            str(d.get("accgorup", "")).strip().lower(),
            str(d.get("itemdescr", "")).strip().lower(),
            str(d.get("color", "")).strip().lower(),
            str(d.get("size", "")).strip().lower(),
        )
        if detail_key in seen_details:
            return f"Duplicate item found in details at row {idx}: {d.get('itemdescr')} ({d.get('color')}, {d.get('size')})."
        seen_details.add(detail_key)

        seen_batches = set()
        for b in d.get("batches", []):
            batchno = str(b.get("batchno", "")).strip().lower()
            if batchno in seen_batches:
                return f"Duplicate batchno '{b.get('batchno')}' in detail row {idx}."
            seen_batches.add(batchno)

    return None


@csrf_exempt
def accessories_inward_list_create(request):
    # GET: List all inward records
    if request.method == "GET":
        headers = Accessories_Inward.objects.all().order_by("-sl")
        result = [serialize_inward(h) for h in headers]
        return JsonResponse({"status": "success", "data": result}, status=200)

    # POST: Create header + details + batches
    if request.method == "POST":
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({"status": "error", "message": "Invalid JSON payload."}, status=400)

        error = validate_duplicates(data)
        if error:
            return JsonResponse({"status": "error", "message": error}, status=409)

        try:
            with transaction.atomic():
                header = Accessories_Inward.objects.create(
                    inwardno=data["inwardno"],
                    inwarddate=parse_datetime(data["inwarddate"]),
                    jonno=data.get("jonno"),
                    pono=data.get("pono"),
                    podate=parse_datetime(data["podate"]) if data.get("podate") else None,
                    poyear=data.get("poyear"),
                    dcref=data.get("dcref"),
                    dcdate=parse_datetime(data["dcdate"]) if data.get("dcdate") else None,
                    suppliername=data["suppliername"],
                )

                for d in data.get("details", []):
                    detail = Accessories_Inward_Details.objects.create(
                        sl=header,
                        accgorup=d["accgorup"],
                        itemdescr=d["itemdescr"],
                        color=d["color"],
                        size=d["size"],
                        poqty=d["poqty"],
                        uom=d["uom"],
                        previousinwardqty=d["previousinwardqty"],
                        balnceqty=d["balnceqty"],
                        inwardwgt=d["inwardwgt"],
                        inwardqty=d["inwardqty"],
                        total_batch=d["total_batch"],
                    )

                    batches_to_create = [
                        Accessories_Inward_Batch(
                            id=detail,
                            inwarddate=parse_datetime(b["inwarddate"]),
                            pono=b["pono"],
                            batchno=b["batchno"],
                            batchwgt=b["batchwgt"],
                            batchqty=b["batchqty"],
                        )
                        for b in d.get("batches", [])
                    ]
                    if batches_to_create:
                        Accessories_Inward_Batch.objects.bulk_create(batches_to_create)

            return JsonResponse(
                {"status": "success", "message": "Created successfully", "data": serialize_inward(header)},
                status=201,
            )
        except KeyError as e:
            return JsonResponse({"status": "error", "message": f"Missing required field: {e}"}, status=400)
        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)}, status=500)

    # PUT: Update by passing "sl" in JSON body (or ?sl=1)
    if request.method == "PUT":
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({"status": "error", "message": "Invalid JSON payload."}, status=400)

        sl = data.get("sl") or request.GET.get("sl")
        if not sl:
            return JsonResponse({"status": "error", "message": "sl is required for PUT."}, status=400)

        return accessories_inward_detail(request, sl=sl)

    # DELETE: Delete by passing "sl" in JSON body or query param (?sl=1)
    if request.method == "DELETE":
        sl = request.GET.get("sl")
        if not sl and request.body:
            try:
                data = json.loads(request.body)
                sl = data.get("sl")
            except json.JSONDecodeError:
                return JsonResponse({"status": "error", "message": "Invalid JSON payload."}, status=400)

        if not sl:
            return JsonResponse({"status": "error", "message": "sl is required for DELETE."}, status=400)

        return accessories_inward_detail(request, sl=sl)

    return JsonResponse({"status": "error", "message": "Method not allowed"}, status=405)


@csrf_exempt
def accessories_inward_detail(request, sl):
    try:
        header = Accessories_Inward.objects.get(sl=sl)
    except Accessories_Inward.DoesNotExist:
        return JsonResponse({"status": "error", "message": "Record not found."}, status=404)

    # GET: Single record
    if request.method == "GET":
        return JsonResponse({"status": "success", "data": serialize_inward(header)}, status=200)


    # POST: Add a new Accessories_Inward_Details row under this header (sl)
    if request.method == "POST":
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({"status": "error", "message": "Invalid JSON payload."}, status=400)

        try:
            with transaction.atomic():
                detail = Accessories_Inward_Details.objects.create(
                    sl=header,
                    accgorup=data["accgorup"],
                    itemdescr=data["itemdescr"],
                    color=data["color"],
                    size=data["size"],
                    poqty=Decimal(str(data["poqty"])),
                    uom=data["uom"],
                    previousinwardqty=Decimal(str(data["previousinwardqty"])),
                    balnceqty=Decimal(str(data["balnceqty"])),
                    inwardwgt=Decimal(str(data["inwardwgt"])),
                    inwardqty=Decimal(str(data["inwardqty"])),
                    total_batch=Decimal(str(data["total_batch"])),
                )

                # Optional: also create batches if included in the payload
                batches_to_create = [
                    Accessories_Inward_Batch(
                        id=detail,
                        inwarddate=parse_datetime(b["inwarddate"]),
                        pono=b["pono"],
                        batchno=b["batchno"],
                        batchwgt=Decimal(str(b["batchwgt"])),
                        batchqty=Decimal(str(b["batchqty"])),
                    )
                    for b in data.get("batches", [])
                ]
                if batches_to_create:
                    Accessories_Inward_Batch.objects.bulk_create(batches_to_create)

            return JsonResponse(
                {
                    "status": "success",
                    "message": "Detail added successfully",
                    "data": {
                        "id": detail.id,
                        "sl": detail.sl_id,
                        "accgorup": detail.accgorup,
                        "itemdescr": detail.itemdescr,
                        "color": detail.color,
                        "size": detail.size,
                        "poqty": str(detail.poqty),
                        "uom": detail.uom,
                        "previousinwardqty": str(detail.previousinwardqty),
                        "balnceqty": str(detail.balnceqty),
                        "inwardwgt": str(detail.inwardwgt),
                        "inwardqty": str(detail.inwardqty),
                        "total_batch": str(detail.total_batch),
                    },
                },
                status=201,
            )
        except KeyError as e:
            return JsonResponse({"status": "error", "message": f"Missing required field: {e}"}, status=400)
        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)}, status=500)

    # PUT: Update header and replace details/batches cleanly
    if request.method == "PUT":
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({"status": "error", "message": "Invalid JSON payload."}, status=400)

        error = validate_duplicates(data, exclude_sl=sl)
        if error:
            return JsonResponse({"status": "error", "message": error}, status=409)

        try:
            with transaction.atomic():
                header.inwardno = data["inwardno"]
                header.inwarddate = parse_datetime(data["inwarddate"])
                header.jonno = data.get("jonno")
                header.pono = data.get("pono")
                header.podate = parse_datetime(data["podate"]) if data.get("podate") else None
                header.poyear = data.get("poyear")
                header.dcref = data.get("dcref")
                header.dcdate = parse_datetime(data["dcdate"]) if data.get("dcdate") else None
                header.suppliername = data["suppliername"]
                header.save()

                # Because on_delete=DO_NOTHING, delete children manually before recreating
                existing_details = Accessories_Inward_Details.objects.filter(sl=header)
                Accessories_Inward_Batch.objects.filter(id__in=existing_details).delete()
                existing_details.delete()

                for d in data.get("details", []):
                    detail = Accessories_Inward_Details.objects.create(
                        sl=header,
                        accgorup=d["accgorup"],
                        itemdescr=d["itemdescr"],
                        color=d["color"],
                        size=d["size"],
                        poqty=d["poqty"],
                        uom=d["uom"],
                        previousinwardqty=d["previousinwardqty"],
                        balnceqty=d["balnceqty"],
                        inwardwgt=d["inwardwgt"],
                        inwardqty=d["inwardqty"],
                        total_batch=d["total_batch"],
                    )
                    batches_to_create = [
                        Accessories_Inward_Batch(
                            id=detail,
                            inwarddate=parse_datetime(b["inwarddate"]),
                            pono=b["pono"],
                            batchno=b["batchno"],
                            batchwgt=b["batchwgt"],
                            batchqty=b["batchqty"],
                        )
                        for b in d.get("batches", [])
                    ]
                    if batches_to_create:
                        Accessories_Inward_Batch.objects.bulk_create(batches_to_create)

            return JsonResponse(
                {"status": "success", "message": "Updated successfully", "data": serialize_inward(header)},
                status=200,
            )
        except KeyError as e:
            return JsonResponse({"status": "error", "message": f"Missing required field: {e}"}, status=400)
        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)}, status=500)

    # DELETE: Delete batches -> details -> header (required because of on_delete=DO_NOTHING)
    if request.method == "DELETE":
        try:
            with transaction.atomic():
                details = Accessories_Inward_Details.objects.filter(sl=header)
                Accessories_Inward_Batch.objects.filter(id__in=details).delete()
                details.delete()
                header.delete()
            return JsonResponse({"status": "success", "message": "Deleted successfully"}, status=200)
        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)}, status=500)

    return JsonResponse({"status": "error", "message": "Method not allowed"}, status=405)



def serialize_batch(obj):
    return {
        "sl": obj.sl,
        "id": obj.id_id,  # ForeignKey raw value
        "inwarddate": obj.inwarddate.isoformat() if obj.inwarddate else None,
        "pono": obj.pono,
        "batchno": obj.batchno,
        "batchwgt": str(obj.batchwgt),
        "batchqty": str(obj.batchqty),
    }


@csrf_exempt
@require_http_methods(["GET", "POST"])
def batch_list_create(request):
    # READ ALL
    if request.method == "GET":
        batches = Accessories_Inward_Batch.objects.all()
        data = [serialize_batch(b) for b in batches]
        return JsonResponse({"status": "success", "data": data}, status=200)

    # CREATE
    if request.method == "POST":
        try:
            body = json.loads(request.body)
            inward_dt = parse_datetime(body["inwarddate"])
            if not inward_dt:
                return JsonResponse(
                    {"status": "error", "message": "Invalid inwarddate format. Use ISO 8601 (e.g. 2026-12-15T10:30:00)."},
                    status=400,
                )

            batch = Accessories_Inward_Batch.objects.create(
                id_id=body["id"],
                inwarddate=inward_dt,
                pono=int(body["pono"]),
                batchno=body["batchno"],
                batchwgt=Decimal(str(body["batchwgt"])),
                batchqty=Decimal(str(body["batchqty"])),
            )
            return JsonResponse({"status": "success", "data": serialize_batch(batch)}, status=201)

        except KeyError as e:
            return JsonResponse({"status": "error", "message": f"Missing field: {str(e)}"}, status=400)
        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)}, status=400)


@csrf_exempt
@require_http_methods(["GET", "PUT", "PATCH", "DELETE"])
def batch_detail_update_delete(request, sl):
    batch = get_object_or_404(Accessories_Inward_Batch, sl=sl)

    # READ SINGLE
    if request.method == "GET":
        return JsonResponse({"status": "success", "data": serialize_batch(batch)}, status=200)

    # UPDATE (Full or Partial)
    if request.method in ["PUT", "PATCH"]:
        try:
            body = json.loads(request.body)

            if "id" in body:
                batch.id_id = body["id"]
            if "inwarddate" in body:
                inward_dt = parse_datetime(body["inwarddate"])
                if not inward_dt:
                    return JsonResponse({"status": "error", "message": "Invalid inwarddate format."}, status=400)
                batch.inwarddate = inward_dt
            if "pono" in body:
                batch.pono = int(body["pono"])
            if "batchno" in body:
                batch.batchno = body["batchno"]
            if "batchwgt" in body:
                batch.batchwgt = Decimal(str(body["batchwgt"]))
            if "batchqty" in body:
                batch.batchqty = Decimal(str(body["batchqty"]))

            batch.save()
            return JsonResponse({"status": "success", "data": serialize_batch(batch)}, status=200)

        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)}, status=400)

    # DELETE
    if request.method == "DELETE":
        batch.delete()
        return JsonResponse({"status": "success", "message": f"Batch {sl} deleted"}, status=200)

@csrf_exempt
@require_http_methods(["GET", "POST", "PUT", "DELETE"])
def batch_master_details(request, sl=None):
    # READ (ALL or SINGLE)
    if request.method == "GET":
        if sl is not None:
            try:
                record = Accessories_Inward_Batch_Details_Master.objects.get(sl=sl)
                data = {
                    "sl": record.sl,
                    "jobno": record.jobno,
                    "pono": record.pono,
                    "accgroup": record.accgroup,
                    "itemdescr": record.itemdescr,
                    "qty": record.qty,
                    "avgwgt": record.avgwgt,
                }
                return JsonResponse({"data": data}, status=200)
            except Accessories_Inward_Batch_Details_Master.DoesNotExist:
                return JsonResponse({"error": "Record not found"}, status=404)

        records = list(Accessories_Inward_Batch_Details_Master.objects.values())
        return JsonResponse({"data": records}, status=200)

    # CREATE
    if request.method == "POST":
        try:
            body = json.loads(request.body)
            record = Accessories_Inward_Batch_Details_Master.objects.create(
                jobno=body["jobno"],
                pono=body["pono"],
                accgroup=body["accgroup"],
                itemdescr=body["itemdescr"],
                qty=body["qty"],
                avgwgt=body["avgwgt"],
            )
            return JsonResponse(
                {"message": "Created successfully", "sl": record.sl},
                status=201,
            )
        except KeyError as e:
            return JsonResponse({"error": f"Missing field: {e}"}, status=400)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)

    # For PUT and DELETE, 'sl' is required
    if sl is None:
        return JsonResponse({"error": "ID (sl) is required"}, status=400)

    try:
        record = Accessories_Inward_Batch_Details_Master.objects.get(sl=sl)
    except Accessories_Inward_Batch_Details_Master.DoesNotExist:
        return JsonResponse({"error": "Record not found"}, status=404)

    # UPDATE
    if request.method == "PUT":
        try:
            body = json.loads(request.body)
            record.jobno = body.get("jobno", record.jobno)
            record.pono = body.get("pono", record.pono)
            record.accgroup = body.get("accgroup", record.accgroup)
            record.itemdescr = body.get("itemdescr", record.itemdescr)
            record.qty = body.get("qty", record.qty)
            record.avgwgt = body.get("avgwgt", record.avgwgt)
            record.save()
            return JsonResponse({"message": "Updated successfully"}, status=200)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)

    # DELETE
    if request.method == "DELETE":
        record.delete()
        return JsonResponse({"message": "Deleted successfully"}, status=200)

import socket
import re
import time

from decimal import Decimal
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods


SCALE_IP = "10.1.21.191"
SCALE_PORT = 4321

SCALE_PATTERN = re.compile(
    rb"\x02\s*([+-]?\d+(?:\.\d+)?)\r([^\r\n]*)\r\n"
)


def read_scale_weight():

    buffer = b""
    previous_weight = None
    stable_count = 0

    deadline = time.monotonic() + 10

    with socket.create_connection(
        (SCALE_IP, SCALE_PORT),
        timeout=5
    ) as client:

        while time.monotonic() < deadline:

            client.settimeout(
                max(0.1, deadline - time.monotonic())
            )

            data = client.recv(1024)

            if not data:
                raise ConnectionError("Scale disconnected")

            buffer += data

            while b"\r\n" in buffer:

                frame, buffer = buffer.split(b"\r\n", 1)

                match = SCALE_PATTERN.fullmatch(
                    frame + b"\r\n"
                )

                if not match:
                    previous_weight = None
                    stable_count = 0
                    continue

                weight = Decimal(
                    match.group(1).decode("ascii")
                )

                if weight < 0:
                    previous_weight = None
                    stable_count = 0
                    continue

                if weight == previous_weight:
                    stable_count += 1
                else:
                    previous_weight = weight
                    stable_count = 1

                if stable_count >= 3:
                    return weight

            if len(buffer) > 4096:
                raise ValueError("Invalid scale data")

    raise TimeoutError("Stable weight not received")


@require_http_methods(["GET"])
def get_scale_weight(request):

    try:

        weight = read_scale_weight()

        response = JsonResponse({
            "status": True,
            "message": "Weight captured successfully",
            "weight": str(weight),
            "unit": "g"
        })

        response["Cache-Control"] = "no-store"

        return response

    except (OSError, ValueError):

        return JsonResponse({
            "status": False,
            "error": "Unable to read stable scale weight"
        }, status=503)

REQUIRED_FIELDS = (
    "jobno",
    "pono",
    "accgroup",
    "itemdescr",
    "wastage_method",
    "totalwgt",
    "wastecount",
    "avgwgt",
    "Acc_count",
)
DECIMAL_FIELDS = {"totalwgt", "avgwgt"}  # removed "wastage_method"
INT_FIELDS = {"pono", "Acc_count"}


def _serialize(obj):
    return {
        "sl": obj.sl,
        "jobno": obj.jobno,
        "pono": obj.pono,
        "accgroup": obj.accgroup,
        "itemdescr": obj.itemdescr,
        "wastage_method": obj.wastage_method,  # returned directly as string
        "totalwgt": str(obj.totalwgt),
        "wastecount": obj.wastecount,
        "avgwgt": str(obj.avgwgt),
        "Acc_count": obj.Acc_count,
    }


def _parse_json(request):
    if not request.body:
        return {}
    data = json.loads(request.body)
    if not isinstance(data, dict):
        raise ValueError("Request body must be a JSON object")
    return data


def _assign_field(obj, field, value):
    if field in DECIMAL_FIELDS:
        if isinstance(value, bool) or value is None or value == "":
            raise ValueError(f"{field} must be a valid decimal number")
        try:
            setattr(obj, field, Decimal(str(value)))
        except InvalidOperation as exc:
            raise ValueError(f"{field} must be a valid decimal number") from exc
    elif field in INT_FIELDS:
        if isinstance(value, (bool, float)) or value is None or value == "":
            raise ValueError(f"{field} must be an integer")
        try:
            setattr(obj, field, int(value))
        except (ValueError, TypeError) as exc:
            raise ValueError(f"{field} must be an integer") from exc
    else:
        if value is None or isinstance(value, (bool, list, dict)):
            raise ValueError(f"{field} must be a string")
        setattr(obj, field, str(value).strip())


def _resolve_sl(path_sl, request, data=None):
    if path_sl is not None:
        return path_sl
    if data and data.get("sl") is not None:
        return data.get("sl")
    return request.GET.get("sl")


@csrf_exempt
def accessories_wastage_api(request, sl=None):
    # ---------- READ (GET) ----------
    if request.method == "GET":
        record_id = _resolve_sl(sl, request)
        if record_id is not None:
            try:
                obj = Accessories_Wasteage_Master.objects.get(pk=int(record_id))
                return JsonResponse({"data": _serialize(obj)}, status=200)
            except (ValueError, TypeError):
                return JsonResponse({"error": "Invalid sl value"}, status=400)
            except Accessories_Wasteage_Master.DoesNotExist:
                return JsonResponse({"error": "Record not found"}, status=404)

        qs = Accessories_Wasteage_Master.objects.all().order_by("sl")
        for param in ("jobno", "pono", "accgroup", "wastecount", "wastage_method"):
            value = request.GET.get(param)
            if value not in (None, ""):
                try:
                    qs = qs.filter(**{param: int(value) if param == "pono" else value})
                except ValueError:
                    return JsonResponse({"error": f"Invalid {param} filter"}, status=400)

        records = [_serialize(item) for item in qs]
        return JsonResponse({"count": len(records), "data": records}, status=200)

    # Parse JSON body for write methods
    try:
        data = _parse_json(request)
    except (json.JSONDecodeError, ValueError) as exc:
        return JsonResponse({"error": str(exc) or "Invalid JSON payload"}, status=400)

    # ---------- CREATE (POST) ----------
    if request.method == "POST":
        missing = [f for f in REQUIRED_FIELDS if f not in data or data[f] is None]
        if missing:
            return JsonResponse(
                {"error": "Missing required fields", "fields": missing},
                status=400,
            )

        obj = Accessories_Wasteage_Master()
        try:
            for field in REQUIRED_FIELDS:
                _assign_field(obj, field, data[field])
            obj.full_clean()
            obj.save()
        except ValidationError as exc:
            return JsonResponse(
                {"error": "Validation failed", "details": exc.message_dict},
                status=400,
            )
        except ValueError as exc:
            return JsonResponse({"error": str(exc)}, status=400)

        return JsonResponse(
            {"message": "Created successfully", "data": _serialize(obj)},
            status=201,
        )

    # ---------- UPDATE (PUT / PATCH) ----------
    if request.method in ("PUT", "PATCH"):
        record_id = _resolve_sl(sl, request, data)
        if record_id is None:
            return JsonResponse({"error": "sl is required for update"}, status=400)

        try:
            obj = Accessories_Wasteage_Master.objects.get(pk=int(record_id))
        except (ValueError, TypeError):
            return JsonResponse({"error": "Invalid sl value"}, status=400)
        except Accessories_Wasteage_Master.DoesNotExist:
            return JsonResponse({"error": "Record not found"}, status=404)

        if request.method == "PUT":
            missing = [f for f in REQUIRED_FIELDS if f not in data or data[f] is None]
            if missing:
                return JsonResponse(
                    {"error": "Missing required fields for PUT", "fields": missing},
                    status=400,
                )
            fields_to_update = REQUIRED_FIELDS
        else:
            fields_to_update = [f for f in REQUIRED_FIELDS if f in data]
            if not fields_to_update:
                return JsonResponse(
                    {"error": "No valid fields provided to update"},
                    status=400,
                )

        try:
            for field in fields_to_update:
                _assign_field(obj, field, data[field])
            obj.full_clean()
            obj.save()
        except ValidationError as exc:
            return JsonResponse(
                {"error": "Validation failed", "details": exc.message_dict},
                status=400,
            )
        except ValueError as exc:
            return JsonResponse({"error": str(exc)}, status=400)

        return JsonResponse(
            {"message": "Updated successfully", "data": _serialize(obj)},
            status=200,
        )

    # ---------- DELETE (DELETE) ----------
    if request.method == "DELETE":
        record_id = _resolve_sl(sl, request, data)
        if record_id is None:
            return JsonResponse({"error": "sl is required for delete"}, status=400)

        try:
            obj = Accessories_Wasteage_Master.objects.get(pk=int(record_id))
        except (ValueError, TypeError):
            return JsonResponse({"error": "Invalid sl value"}, status=400)
        except Accessories_Wasteage_Master.DoesNotExist:
            return JsonResponse({"error": "Record not found"}, status=404)

        deleted_sl = obj.sl
        obj.delete()
        return JsonResponse(
            {"message": "Deleted successfully", "sl": deleted_sl},
            status=200,
        )

    return JsonResponse({"error": f"Method {request.method} not allowed"}, status=405)