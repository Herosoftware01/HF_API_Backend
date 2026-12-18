import datetime
import json
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from .models import VueAccPodetails, VueAccPodetails1, TrsGatemoduleInward,Lotsticker, Accessories_Inward,Accessories_Inward_Batch,Accessories_Inward_Details
from django.views.decorators.csrf import csrf_exempt
from django.db import transaction
from django.utils.dateparse import parse_datetime,parse_date
from decimal import Decimal
from django.views.decorators.http import require_http_methods
from django.shortcuts import get_object_or_404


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