from django.http import JsonResponse
from .models import (ViewCuttingDelPrint,
ViewKnitDelivery,ViewCutsecFabricdelivery,
VueAccInhTransfer,VueAccProdDel,
TrsGatemodule, CuttingPrintembdel,
ViewYarnProcessDelivery,VueAccProcDel,
ViewAccinwardVerification,ViewFabricDeliveryProcess,
ViewMistakeqtyPrint,ViewUnitPcdelivery,VueRibDeliveryDetails,ViewGdwnFabricDeliveryPlan,
TrsApidtls,ViewFabricDeliveryRepl,HerofashionUser,Holiday,RoleModulePermission,Unit_Campaus_Master,MasUnit,
Dc_Reciver_Verify,ViewGeneralDeiveryType1,ViewGenStockIssue,ModuleMaster,
DC_inch_Verify_module_pre,ViewAccBillDetails,VueVech,Msuppliers,Mstaffdtls)
import json
from django.views.decorators.csrf import csrf_exempt
from django.forms.models import model_to_dict
from django.utils.dateparse import  parse_datetime
from django.core.exceptions import ValidationError
from decimal import Decimal, InvalidOperation
from django.db import IntegrityError, transaction
from django.db import transaction
from django.http.multipartparser import MultiPartParser, MultiPartParserError
from django.utils import timezone
from datetime import date, datetime,date as date_type
from django.views.decorators.http import require_http_methods
import re
from django.db.models import Max
from django.views.decorators.http import require_GET
from django.db.models.functions import Trim,LTrim
from django.db.models import Q


def cutting_del_print(request, id=None):
    selected_id = id if id is not None else request.GET.get("id")
    queryset = ViewCuttingDelPrint.objects.using('demo').all()

    if selected_id not in (None, ""):
        try:
            selected_id = int(selected_id)
        except ValueError:
            return JsonResponse({
                "status": False,
                "message": "id must be an integer.",
            }, status=400)

        data = list(queryset.filter(id=selected_id).values())
    else:
        options = (
            queryset.values("id", "del_field", "jobno")
            .distinct()
            .order_by("-id")
        )

        seen = {}
        for option in options:
            dc_id = option.get("id")
            if dc_id is None:
                continue

            del_val = (option.get("del_field") or "").strip()
            job_val = str(option.get("jobno") or "").strip()

            if dc_id not in seen:
                seen[dc_id] = {
                    "id": dc_id,
                    "del_field": del_val,
                    "jobno": job_val,
                }
            else:
                if not seen[dc_id]["del_field"] and del_val:
                    seen[dc_id]["del_field"] = del_val
                if not seen[dc_id]["jobno"] and job_val:
                    seen[dc_id]["jobno"] = job_val

        data = list(seen.values())

    return JsonResponse({
        "status": True,
        "message": "Success",
        "count": len(data),
        "data": data,
    })

def cutting_bit_print(request, id=None):
    selected_id = id if id is not None else request.GET.get("id")
    queryset = CuttingPrintembdel.objects.using('demo').all()

    if selected_id not in (None, ""):
        try:
            selected_id = int(selected_id)
        except ValueError:
            return JsonResponse({
                "status": False,
                "message": "id must be an integer.",
            }, status=400)

        data = list(queryset.filter(id=selected_id).values())
    else:
        options = (
            queryset.values("id", "toad", "jobno")
            .distinct()
            .order_by("id")
        )

        # Keep one clean record per DC id
        seen = {}
        for option in options:
            dc_id = option["id"]
            if dc_id not in seen:
                seen[dc_id] = {
                    "id": dc_id,
                    "toad": (option.get("toad") or "").strip(),
                    "jobno": str(option.get("jobno") or "").strip(),
                }
            else:
                # Fill in if the first row for this DC had empty toad/jobno
                if not seen[dc_id]["toad"] and option.get("toad"):
                    seen[dc_id]["toad"] = option["toad"].strip()
                if not seen[dc_id]["jobno"] and option.get("jobno"):
                    seen[dc_id]["jobno"] = str(option["jobno"]).strip()

        data = list(seen.values())

    return JsonResponse({
        "status": True,
        "message": "Success",
        "count": len(data),
        "data": data,
    })

def yarn_process_delivery(request, dcno=None):
    selected_dcno = dcno if dcno is not None else request.GET.get("dcno")
    queryset = ViewYarnProcessDelivery.objects.using('test').all()

    if selected_dcno not in (None, ""):
        selected_dcno = str(selected_dcno).strip()
        data = list(queryset.filter(dcno=selected_dcno).values())
    else:
        options = (
            queryset.values("dcno", "sup_name", "orderno")
            .distinct()
            .order_by("dcno")
        )

        seen = {}
        for option in options:
            dc_val = str(option.get("dcno") or "").strip()
            if not dc_val:
                continue

            sup_val = (option.get("sup_name") or "").strip()
            order_val = str(option.get("orderno") or "").strip()

            if dc_val not in seen:
                seen[dc_val] = {
                    "dcno": dc_val,
                    "sup_name": sup_val,
                    "orderno": order_val,
                }
            else:
                if not seen[dc_val]["sup_name"] and sup_val:
                    seen[dc_val]["sup_name"] = sup_val
                if not seen[dc_val]["orderno"] and order_val:
                    seen[dc_val]["orderno"] = order_val

        data = list(seen.values())

    return JsonResponse({
        "status": True,
        "message": "Success",
        "count": len(data),
        "data": data,
    })


def knitting_del_print(request, dcno=None):
    selected_dcno = dcno if dcno is not None else request.GET.get("dcno")
    queryset = ViewKnitDelivery.objects.using('test').all()

    if selected_dcno not in (None, ""):
        try:
            selected_dcno = int(selected_dcno)
        except ValueError:
            return JsonResponse({
                "status": False,
                "message": "dcno must be an integer.",
            }, status=400)

        data = list(queryset.filter(dcno=selected_dcno).values())
    else:
        dc_options = queryset.values("dcno", "knit_name").distinct().order_by("dcno")
        data = [
            {"dcno": option["dcno"], "supplier": option["knit_name"]}
            for option in dc_options
        ]

    return JsonResponse({
        "status": True,
        "message": "Success",
        "count": len(data),
        "data": data
    })


def acc_prod_del_print(request, no=None):
    selected_no = no if no is not None else request.GET.get("no")
    queryset = VueAccProdDel.objects.using('test').all()

    if selected_no not in (None, ""):
        try:
            selected_no = int(selected_no)
        except ValueError:
            return JsonResponse({
                "status": False,
                "message": "no must be an integer.",
            }, status=400)

        data = list(queryset.filter(no=selected_no).values())
    else:
        prod_options = (
            queryset.values("no", "supplier", "orderno")
            .distinct()
            .order_by("-no")
        )
        data = [
            {
                "no": option["no"],
                "supplier": option["supplier"],
                "orderno": option["orderno"],
            }
            for option in prod_options
        ]

    return JsonResponse({
        "status": True,
        "message": "Success",
        "count": len(data),
        "data": data,
    })
def acc_proc_del_print(request, no=None):
    selected_no = no if no is not None else request.GET.get("no")
    queryset = VueAccProcDel.objects.using('test').all()

    if selected_no not in (None, ""):
        try:
            selected_no = int(selected_no)
        except ValueError:
            return JsonResponse({
                "status": False,
                "message": "no must be an integer.",
            }, status=400)

        data = list(queryset.filter(no=selected_no).values())
    else:
        proc_options = (
            queryset.values("no", "supplier", "orderno")
            .distinct()
            .order_by("-no")
        )
        data = [
            {
                "no": option["no"],
                "supplier": option["supplier"],
                "orderno": option["orderno"],
            }
            for option in proc_options
        ]

    return JsonResponse({
        "status": True,
        "message": "Success",
        "count": len(data),
        "data": data,
    })


def acc_inhouse_transfer(request, no=None):
    selected_no = no if no is not None else request.GET.get("no")
    queryset = VueAccInhTransfer.objects.using('test').all()

    if selected_no not in (None, ""):
        try:
            selected_no = int(selected_no)
        except ValueError:
            return JsonResponse({
                "status": False,
                "message": "no must be an integer.",
            }, status=400)

        data = list(queryset.filter(no=selected_no).values())
    else:
        transfer_options = (
            queryset.values("no", "orderno", "frmdpt", "todept")
            .distinct()
            .order_by("-no")  # Descending order
        )

        data = [
            {
                "no": option["no"],
                "orderno": option["orderno"],
                "from_department": option["frmdpt"],
                "to_department": option["todept"],
            }
            for option in transfer_options
        ]

    return JsonResponse({
        "status": True,
        "message": "Success",
        "count": len(data),
        "data": data,
    })

def fabric_process_delivery(request, no=None):
    # Accept from URL param or either query param ('no' or 'dcno')
    selected_no = (
        no
        if no is not None
        else (request.GET.get("no") or request.GET.get("dcno"))
    )
    queryset = ViewFabricDeliveryProcess.objects.using('test').all()

    if selected_no not in (None, ""):
        try:
            selected_no = int(selected_no)
        except ValueError:
            return JsonResponse({
                "status": False,
                "message": "no must be an integer.",
            }, status=400)

        # Filter by 'no' (matching the primary key on ViewFabricDeliveryProcess)
        data = list(queryset.filter(no=selected_no).values())
    else:
        delivery_options = (
            queryset.values("no", "su_name", "orderno", "del_unit")
            .distinct()
            .order_by("-no")
        )
        data = [
            {
                "no": option["no"],
                "supplier": option["su_name"],
                "orderno": option["orderno"],
                "delivery_unit": option["del_unit"],
            }
            for option in delivery_options
        ]

    return JsonResponse({
        "status": True,
        "message": "Success",
        "count": len(data),
        "data": data,
    })

def mistake_qty_print(request, dcno=None):
    selected_dcno = dcno if dcno is not None else request.GET.get("dcno")
    queryset = ViewMistakeqtyPrint.objects.using('demo').all()

    if selected_dcno not in (None, ""):
        try:
            selected_dcno = int(selected_dcno)
        except ValueError:
            return JsonResponse({
                "status": False,
                "message": "dcno must be an integer.",
            }, status=400)

        data = list(queryset.filter(dcno=selected_dcno).values())
    else:
        dc_options = (
            queryset.values("dcno", "jobno", "toad", "frm")
            .distinct()
            .order_by("-dcno")
        )
        data = [
            {
                "dcno": option["dcno"],
                "jobno": option["jobno"],
                "to_party": option["toad"],
                "from_party": option["frm"],
            }
            for option in dc_options
        ]

    return JsonResponse({
        "status": True,
        "message": "Success",
        "count": len(data),
        "data": data,
    })

def unit_pc_delivery(request, dcno=None):
    selected_dcno = dcno if dcno is not None else request.GET.get("dcno")
    queryset = ViewUnitPcdelivery.objects.using('test').all()

    if selected_dcno not in (None, ""):
        selected_dcno = str(selected_dcno).strip()
        data = list(queryset.filter(dcno=selected_dcno).values())
    else:
        options = (
            queryset.values("dcno", "tou", "jobno")
            .distinct()
            .order_by("-dcno")
        )

        seen = {}
        for option in options:
            dc_val = str(option.get("dcno") or "").strip()
            if not dc_val:
                continue

            tou_val = (option.get("tou") or "").strip()
            job_val = str(option.get("jobno") or "").strip()

            if dc_val not in seen:
                seen[dc_val] = {
                    "dcno": dc_val,
                    "tou": tou_val,
                    "jobno": job_val,
                }
            else:
                if not seen[dc_val]["tou"] and tou_val:
                    seen[dc_val]["tou"] = tou_val
                if not seen[dc_val]["jobno"] and job_val:
                    seen[dc_val]["jobno"] = job_val

        data = list(seen.values())

    return JsonResponse({
        "status": True,
        "message": "Success",
        "count": len(data),
        "data": data,
    })


def CuttingSecFabric(request, dcno=None):
    selected_dcno = dcno if dcno is not None else request.GET.get("dcno")
    queryset = ViewCutsecFabricdelivery.objects.using('demo').all()

    if selected_dcno not in (None, ""):
        selected_dcno = str(selected_dcno).strip()
        data = list(queryset.filter(dcno=selected_dcno).values())
    else:
        options = (
            queryset.values("dcno", "delto", "jobno")
            .distinct()
            .order_by("dcno")
        )

        # Keep one clean record per DC No
        seen = {}
        for option in options:
            dc_val = str(option.get("dcno") or "").strip()
            if not dc_val:
                continue

            delto_val = (option.get("delto") or "").strip()
            jobno_val = str(option.get("jobno") or "").strip()

            if dc_val not in seen:
                seen[dc_val] = {
                    "dcno": dc_val,
                    "delto": delto_val,
                    "jobno": jobno_val,
                }
            else:
                # Fill in if the first row for this DC had empty delto/jobno
                if not seen[dc_val]["delto"] and delto_val:
                    seen[dc_val]["delto"] = delto_val
                if not seen[dc_val]["jobno"] and jobno_val:
                    seen[dc_val]["jobno"] = jobno_val

        data = list(seen.values())

    return JsonResponse({
        "status": True,
        "message": "Success",
        "count": len(data),
        "data": data,
    })


def rib_delivery_print(request, dc=None):
    # Accepts from URL param or query params ('dc' or 'dcno')
    selected_dc = (
        dc
        if dc is not None
        else (request.GET.get("dc") or request.GET.get("dcno"))
    )
    queryset = VueRibDeliveryDetails.objects.using('demo').all()

    if selected_dc not in (None, ""):
        try:
            selected_dc = int(selected_dc)
        except ValueError:
            return JsonResponse({
                "status": False,
                "message": "dc must be an integer.",
            }, status=400)

        data = list(queryset.filter(dc=selected_dc).values())
    else:
        dc_options = (
            queryset.values("dc", "jobno", "deladd", "topbottom_des")
            .distinct()
            .order_by("-dc")
        )
        data = [
            {
                "dc": option["dc"],
                "jobno": option["jobno"],
                "delivery_address": option["deladd"],
                "description": option["topbottom_des"],
            }
            for option in dc_options
        ]

    return JsonResponse({
        "status": True,
        "message": "Success",
        "count": len(data),
        "data": data,
    })


def godown_fabric_delivery_plan(request, dcno=None):
    selected_dcno = dcno if dcno is not None else request.GET.get("dcno")
    queryset = ViewGdwnFabricDeliveryPlan.objects.using('demo').all()

    if selected_dcno not in (None, ""):
        try:
            selected_dcno = int(selected_dcno)
        except ValueError:
            return JsonResponse({
                "status": False,
                "message": "dcno must be an integer.",
            }, status=400)

        data = list(queryset.filter(dcno=selected_dcno).values())
    else:
        dc_options = (
            queryset.values("dcno", "jobno", "frm", "todept")
            .distinct()
            .order_by("-dcno")
        )
        data = [
            {
                "dcno": option["dcno"],
                "jobno": option["jobno"],
                "from_dept": option["frm"],
                "to_dept": option["todept"],
            }
            for option in dc_options
        ]

    return JsonResponse({
        "status": True,
        "message": "Success",
        "count": len(data),
        "data": data,
    })


def fabric_delivery_repl(request, dcno=None):
    selected_dcno = dcno if dcno is not None else request.GET.get("dcno")
    queryset = ViewFabricDeliveryRepl.objects.using("demo").all()

    if selected_dcno not in (None, ""):
        try:
            selected_dcno = int(selected_dcno)
        except ValueError:
            return JsonResponse({
                "status": False,
                "message": "dcno must be an integer.",
            }, status=400)

        data = list(queryset.filter(dcno=selected_dcno).values())
    else:
        dc_options = (
            queryset.values("dcno", "jobno", "frm", "todept")
            .distinct()
            .order_by("-dcno")
        )

        seen = {}
        for option in dc_options:
            dc_val = option.get("dcno")
            if dc_val is None:
                continue

            job_val = str(option.get("jobno") or "").strip()
            frm_val = (option.get("frm") or "").strip()
            to_val = (option.get("todept") or "").strip()

            if dc_val not in seen:
                seen[dc_val] = {
                    "dcno": dc_val,
                    "jobno": job_val,
                    "from_dept": frm_val,
                    "to_dept": to_val,
                }
            else:
                if not seen[dc_val]["jobno"] and job_val:
                    seen[dc_val]["jobno"] = job_val
                if not seen[dc_val]["from_dept"] and frm_val:
                    seen[dc_val]["from_dept"] = frm_val
                if not seen[dc_val]["to_dept"] and to_val:
                    seen[dc_val]["to_dept"] = to_val

        data = list(seen.values())

    return JsonResponse({
        "status": True,
        "message": "Success",
        "count": len(data),
        "data": data,
    })

def general_delivery_type1(request, dcno=None):
    selected_dcno = (
        dcno
        if dcno is not None
        else (request.GET.get("dcno") or request.GET.get("no"))
    )

    today = date.today()

    # Current financial year: April 1 → March 31
    if today.month >= 4:
        fy_start = date(today.year, 4, 1)
        fy_end = date(today.year + 1, 3, 31)
    else:
        fy_start = date(today.year - 1, 4, 1)
        fy_end = date(today.year, 3, 31)

    queryset = (
        ViewGeneralDeiveryType1.objects.using('test')
        .filter(date__gte=fy_start, date__lte=fy_end)
    )

    if selected_dcno not in (None, ""):
        try:
            selected_dcno = int(selected_dcno)
        except ValueError:
            return JsonResponse({
                "status": False,
                "message": "dcno must be an integer.",
            }, status=400)

        data = list(queryset.filter(no=selected_dcno).values())
    else:
        dc_options = (
            queryset.values("no", "suppliername", "department","ty")
            .distinct()
            .order_by("-no")
        )
        data = [
            {
                "dcno": option["no"],
                "supplier": option["suppliername"],
                "department": option["department"],
                "type" : option["ty"]
            }
            for option in dc_options
        ]

    return JsonResponse({
        "status": True,
        "message": "Success",
        "count": len(data),
        "data": data,
    })

def gen_stock_issue(request, no=None):
    selected_no = (
        no
        if no is not None
        else (request.GET.get("no") or request.GET.get("dcno"))
    )

    queryset = ViewGenStockIssue.objects.using("test").filter(
        date__year=timezone.now().year
    )

    if selected_no not in (None, ""):
        try:
            selected_no = int(selected_no)
        except ValueError:
            return JsonResponse({
                "status": False,
                "message": "no must be an integer.",
            }, status=400)

        data = list(queryset.filter(no=selected_no).values())
    else:
        issue_options = (
            queryset.values("no", "frm_dept", "to_dept", "reqno")
            .distinct()
            .order_by("-no")
        )
        data = [
            {
                "no": option["no"],
                "from_dept": option["frm_dept"],
                "to_dept": option["to_dept"],
                "reqno": option["reqno"],
            }
            for option in issue_options
        ]

    return JsonResponse({
        "status": True,
        "message": "Success",
        "count": len(data),
        "data": data,
    })


# --- VIEW ---
@csrf_exempt
def gate_module_api(request, pk=None):

    # ---------------- CORS PREFLIGHT (OPTIONS) ----------------
    if request.method == "OPTIONS":
        response = JsonResponse({"status": True})
        response["Access-Control-Allow-Origin"] = "*"
        response["Access-Control-Allow-Methods"] = "GET, POST, PUT, PATCH, OPTIONS"
        response["Access-Control-Allow-Headers"] = "Content-Type, Authorization, X-Requested-With"
        return response

    # ---------------- GET ----------------
    if request.method == "GET":
        if pk:
            try:
                obj = TrsGatemodule.objects.using("demo").get(pk=pk)
                data = model_to_dict(obj)
                if obj.date:
                    data["date"] = obj.date.strftime("%Y-%m-%d %H:%M:%S")
                return JsonResponse({"status": True, "data": data})
            except TrsGatemodule.DoesNotExist:
                return JsonResponse({"status": False, "message": "Record not found"}, status=404)

        queryset = TrsGatemodule.objects.using("demo").all().order_by("-date")

        dc_no = request.GET.get("no")
        filter_date = request.GET.get("date")

        if dc_no:
            queryset = queryset.filter(no=dc_no)
        if filter_date:
            queryset = queryset.filter(date__date=filter_date)

        # Calculate the next available SL for today
        today_date = datetime.now().date()
        max_sl_dict = TrsGatemodule.objects.using("demo").filter(
            gate_delivery_date__date=today_date
        ).aggregate(Max('sl'))
        next_sl = (max_sl_dict.get('sl__max') or 0) + 1

        data = []
        for obj in queryset:
            item = model_to_dict(obj)
            if obj.date:
                item["date"] = obj.date.strftime("%Y-%m-%d %H:%M:%S")
            item["next_sl"] = next_sl
            data.append(item)

        return JsonResponse({"status": True, "count": len(data), "data": data, "next_sl": next_sl})

    # ---------------- POST ----------------
    elif request.method == "POST":
        try:
            body = json.loads(request.body)
            module = body.get("module")
            qr_code_dtls = body.get("qr_code_dtls")

            if TrsGatemodule.objects.using("demo").filter(
                module=module, qr_code_dtls=qr_code_dtls
            ).exists():
                return JsonResponse({
                    "status": False,
                    "message": "DcNo Already Saved"
                }, status=409)

            date_val = body.get("date")
            print_date_val = body.get("print_delivery_date")
            gate_date_val = body.get("gate_delivery_date")
            inch_verify_date = body.get("inch_verify_date")

            parsed_date = parse_datetime(date_val) if date_val else None

            # --- Auto-generate daily SL ---
            new_sl = 1
            if parsed_date:
                record_date = parsed_date.date()
                max_sl_dict = TrsGatemodule.objects.using("demo").filter(
                    date__date=record_date
                ).aggregate(Max('sl'))

                current_max = max_sl_dict.get('sl__max') or 0
                new_sl = current_max + 1

                if new_sl > 500:
                    return JsonResponse({
                        "status": False,
                        "message": "Daily limit of 500 records reached."
                    }, status=400)

            TrsGatemodule.objects.using("demo").create(
                module=module,
                qr_code_dtls=qr_code_dtls,
                companyid=body.get("companyid"),
                year=body.get("year"),
                no=body.get("no"),
                date=parsed_date,
                jobno=body.get("jobno"),
                suppliername=body.get("suppliername"),
                descr=body.get("descr"),
                rls_bdls=body.get("rls_bdls"),
                kg=body.get("kg"),
                mtrs=body.get("mtrs"),
                verify=body.get("verify"),
                vehicle=body.get("vehicle"),
                driver=body.get("driver"),
                print_delivery_date=parse_datetime(print_date_val) if print_date_val else None,
                gate_delivery_date=parse_datetime(gate_date_val) if gate_date_val else None,
                prepered=body.get("prepered"),
                fhero=body.get("fhero"),
                inch_verify_date=parse_datetime(inch_verify_date) if inch_verify_date else None,
                inch_verify_status=body.get("inch_verify_status"),
                inch_reject_remakrs=body.get("inch_reject_remakrs"),
                inch_remakrs_date=body.get("inch_remakrs_date"),
                sl=new_sl,
                without_inch_verify=body.get("without_inch_verify", False),
                without_iv_date=body.get("without_iv_date"),
            )

            return JsonResponse({"status": True, "message": "Dc Created Successfully"}, status=201)

        except Exception as e:
            return JsonResponse({"status": False, "message": str(e)}, status=400)

    # ---------------- PUT / PATCH ----------------
    elif request.method in ["PUT", "PATCH"]:
        if not pk:
            return JsonResponse({
                "status": False,
                "message": "Record ID is required for updates"
            }, status=400)

        try:
            body = json.loads(request.body)
            obj = TrsGatemodule.objects.using("demo").get(pk=pk)

            if "verify" in body:
                obj.verify = body["verify"]

            if "vehicle" in body:
                obj.vehicle = body["vehicle"]

            if "driver" in body:
                obj.driver = body["driver"]

            if "gate_delivery_date" in body:
                date_str = body["gate_delivery_date"]
                obj.gate_delivery_date = parse_datetime(date_str) if date_str else None

            if "fhero" in body:
                obj.fhero = body["fhero"]

            if "inch_verify_date" in body:
                date_str = body["inch_verify_date"]
                obj.inch_verify_date = parse_datetime(date_str) if date_str else None

            if "inch_verify_status" in body:
                obj.inch_verify_status = body["inch_verify_status"]

            if "inch_reject_remakrs" in body:
                obj.inch_reject_remakrs = body["inch_reject_remakrs"]

            if "inch_remakrs_date" in body:
                obj.inch_remakrs_date = body["inch_remakrs_date"]

            if "without_inch_verify" in body:
                obj.without_inch_verify = body["without_inch_verify"]

            if "without_iv_date" in body:
                obj.without_iv_date = body["without_iv_date"]

            # --- AUTO-GENERATE SL ON GATE VERIFICATION ---
            if "verify" in body and not obj.sl and body.get("without_inch_verify") is not True:
                record_date = datetime.now().date()
                if obj.gate_delivery_date:
                    record_date = obj.gate_delivery_date.date()

                max_sl_dict = TrsGatemodule.objects.using("demo").filter(
                    gate_delivery_date__date=record_date
                ).aggregate(Max('sl'))

                current_max = max_sl_dict.get('sl__max') or 0
                new_sl = current_max + 1

                if new_sl > 500:
                    return JsonResponse({
                        "status": False,
                        "message": "Daily limit of 500 records reached."
                    }, status=400)

                obj.sl = new_sl

            obj.save(using="demo")

            return JsonResponse({
                "status": True,
                "message": "Verification saved successfully",
                "sl": obj.sl,
                "vehicle": obj.vehicle,
                "driver": obj.driver,
            }, status=200)

        except TrsGatemodule.DoesNotExist:
            return JsonResponse({"status": False, "message": "Record not found"}, status=404)
        except Exception as e:
            return JsonResponse({"status": False, "message": str(e)}, status=400)

    # ---------------- FALLBACK ----------------
    return JsonResponse({
        "status": False,
        "message": f"Method '{request.method}' not allowed"
    }, status=405)


def gate_module_api_details(request):

    data = TrsApidtls.objects.using('demo').all()

    data1 = list(data.values())

    return JsonResponse({
        "status": True,
        "message": "Success",
        "count": len(data1),
        "data": data1
    })


def get_user_by_username(request, username=None):
    data = HerofashionUser.objects.all()
    if username is not None:
        data = data.filter(username=username)

    data1 = list(data.values('id', 'username', 'role__name'))

    return JsonResponse({
        "status": True,
        "message": "Success",
        "count": len(data1),
        "data": data1
    })



def get_holidays(request):
    current_year = timezone.now().year

    data = Holiday.objects.using('main').filter(
        dt__year=current_year
    )

    data1 = list(data.values())

    return JsonResponse({
        "status": True,
        "message": "Success",
        "count": len(data1),
        "data": data1
    })




MODULE_ID_PATTERN = re.compile(r"^[a-z][a-z0-9_]*$")

LEGACY_MODULE_IDS = {
    "general": "general_transaction_delivery",
    "general_delivery": "general_transaction_delivery",
    "general_delivery_type1": "general_transaction_delivery",
}


def error_response(message, status=400, **extra):
    response = {
        "status": False,
        "message": message,
    }
    response.update(extra)
    return JsonResponse(response, status=status)


def read_json(request, allow_empty=False):
    if not request.body:
        if allow_empty:
            return {}, None
        return None, error_response("Request body is required")

    try:
        data = json.loads(request.body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return None, error_response("Invalid JSON format")

    if not isinstance(data, dict):
        return None, error_response("JSON body must be an object")

    return data, None


def normalize_module_id(module_id):
    if not isinstance(module_id, str):
        return None

    module_id = module_id.strip()

    if not module_id:
        return None

    return LEGACY_MODULE_IDS.get(module_id, module_id)


def serialize_module(module):
    return {
        "module_id": module.module_id,
        "module_name": module.module_name,
        "description": module.description,
        "path": module.path,
        "display_order": module.display_order,
        "is_active": module.is_active,
    }


def validate_module_payload(data, partial=False):
    values = {}
    errors = {}

    if not partial or "module_name" in data:
        module_name = data.get("module_name")

        if not isinstance(module_name, str) or not module_name.strip():
            errors["module_name"] = "Module name is required"
        elif len(module_name.strip()) > 255:
            errors["module_name"] = "Maximum length is 255"
        else:
            values["module_name"] = module_name.strip()

    if not partial or "description" in data:
        description = data.get("description", "")

        if not isinstance(description, str):
            errors["description"] = "Description must be a string"
        else:
            values["description"] = description.strip()

    if not partial or "path" in data:
        path = data.get("path", "")

        if not isinstance(path, str):
            errors["path"] = "Path must be a string"
        elif len(path.strip()) > 255:
            errors["path"] = "Maximum length is 255"
        else:
            values["path"] = path.strip()

    if not partial or "display_order" in data:
        display_order = data.get("display_order", 0)

        if (
            isinstance(display_order, bool)
            or not isinstance(display_order, int)
            or display_order < 0
        ):
            errors["display_order"] = (
                "Display order must be a non-negative integer"
            )
        else:
            values["display_order"] = display_order

    if not partial or "is_active" in data:
        is_active = data.get("is_active", True)

        if not isinstance(is_active, bool):
            errors["is_active"] = "is_active must be true or false"
        else:
            values["is_active"] = is_active

    return values, errors


# Keep csrf_exempt only when this endpoint is protected using token/JWT
# authentication. With Django session authentication, use CSRF protection.
@csrf_exempt
@require_http_methods(["GET", "POST"])
def module_collection(request):
    """
    GET  /dcapp/dc_modules/
    POST /dcapp/dc_modules/
    """

    if request.method == "GET":
        include_inactive = (
            request.GET.get("include_inactive", "false").lower()
            in {"true", "1", "yes"}
        )

        modules = ModuleMaster.objects.all()

        if not include_inactive:
            modules = modules.filter(is_active=True)

        modules = modules.order_by("display_order", "module_name")

        return JsonResponse(
            [serialize_module(module) for module in modules],
            safe=False,
        )

    data, error = read_json(request)

    if error:
        return error

    module_id = data.get("module_id")

    if not isinstance(module_id, str):
        return error_response("module_id is required")

    module_id = module_id.strip()

    if not MODULE_ID_PATTERN.fullmatch(module_id):
        return error_response(
            "module_id must start with a lowercase letter and contain "
            "only lowercase letters, numbers, and underscores"
        )

    if module_id in LEGACY_MODULE_IDS:
        return error_response(
            "This module_id is a legacy alias",
            canonical_module_id=LEGACY_MODULE_IDS[module_id],
        )

    values, validation_errors = validate_module_payload(data)

    if validation_errors:
        return error_response(
            "Validation failed",
            errors=validation_errors,
        )

    try:
        module = ModuleMaster(module_id=module_id, **values)
        module.full_clean()
        module.save(force_insert=True)
    except ValidationError as exception:
        return error_response(
            "Validation failed",
            errors=getattr(
                exception,
                "message_dict",
                {"non_field_errors": exception.messages},
            ),
        )
    except IntegrityError:
        return error_response(
            "A module with this module_id already exists",
            status=409,
        )

    return JsonResponse(
        {
            "status": True,
            "message": "Module created successfully",
            "module": serialize_module(module),
        },
        status=201,
    )


@csrf_exempt
@require_http_methods(["GET", "PATCH", "DELETE"])
def module_detail(request, module_id):
    """
    GET    /dcapp/dc_modules/<module_id>/
    PATCH  /dcapp/dc_modules/<module_id>/
    DELETE /dcapp/dc_modules/<module_id>/
    """

    try:
        module = ModuleMaster.objects.get(module_id=module_id)
    except ModuleMaster.DoesNotExist:
        return error_response("Module not found", status=404)

    if request.method == "GET":
        return JsonResponse(serialize_module(module))

    if request.method == "DELETE":
        module.is_active = False
        module.save(update_fields=("is_active", "updated_at"))

        return JsonResponse({
            "status": True,
            "message": "Module deactivated successfully",
            "module": serialize_module(module),
        })

    data, error = read_json(request)

    if error:
        return error

    if "module_id" in data and data["module_id"] != module.module_id:
        return error_response("module_id cannot be changed")

    values, validation_errors = validate_module_payload(
        data,
        partial=True,
    )

    if validation_errors:
        return error_response(
            "Validation failed",
            errors=validation_errors,
        )

    try:
        with transaction.atomic():
            module = ModuleMaster.objects.select_for_update().get(
                module_id=module_id
            )

            for field, value in values.items():
                setattr(module, field, value)

            module.full_clean()
            module.save()
    except ValidationError as exception:
        return error_response(
            "Validation failed",
            errors=getattr(
                exception,
                "message_dict",
                {"non_field_errors": exception.messages},
            ),
        )

    return JsonResponse({
        "status": True,
        "message": "Module updated successfully",
        "module": serialize_module(module),
    })


@csrf_exempt
def manage_role_permissions(request, role_param=None):
 
    if request.method == "GET":

        role = role_param or request.GET.get("role")

        # GET all data without role parameter
        if not role:

            data = list(
                RoleModulePermission.objects.all()
                .order_by("id")
                .values(
                    "id",
                    "role",
                    "module_id",
                    "is_enabled",
                    "created_at",
                    "updated_at",
                )
            )

            return JsonResponse({
                "status": True,
                "message": "All role module permissions retrieved successfully",
                "count": len(data),
                "data": data,
            })

        # GET data for specific role
        role = role.strip()

        modules = list(
            ModuleMaster.objects.filter(is_active=True).order_by(
                "display_order",
                "module_name",
            )
        )

        stored_permissions = dict(
            RoleModulePermission.objects.filter(
                role=role
            ).values_list(
                "module_id",
                "is_enabled",
            )
        )

        response = []

        for module in modules:
            module_data = serialize_module(module)

            module_data["is_enabled"] = stored_permissions.get(
                module.module_id,
                False,
            )

            response.append(module_data)

        return JsonResponse({
            "status": True,
            "message": "Role permissions retrieved successfully",
            "count": len(response),
            "data": response,
        })

    if request.method == "POST":
        data, error = read_json(request)

        if error:
            return error

        role = data.get("role")

        if not isinstance(role, str) or not role.strip():
            return error_response("Role is required")

        role = role.strip()
        permissions = data.get("permissions", [])

        if not isinstance(permissions, list):
            return error_response("permissions must be an array")

        normalized_permissions = {}
        invalid_items = []

        for index, permission in enumerate(permissions):
            if not isinstance(permission, dict):
                invalid_items.append({
                    "index": index,
                    "message": "Permission must be an object",
                })
                continue

            requested_id = permission.get("module_id")
            module_id = normalize_module_id(requested_id)
            is_enabled = permission.get("is_enabled", False)

            if not module_id:
                invalid_items.append({
                    "index": index,
                    "message": "module_id is required",
                })
                continue

            if not isinstance(is_enabled, bool):
                invalid_items.append({
                    "index": index,
                    "module_id": requested_id,
                    "message": "is_enabled must be true or false",
                })
                continue

            if module_id in normalized_permissions:
                invalid_items.append({
                    "index": index,
                    "module_id": requested_id,
                    "message": "Duplicate module_id",
                })
                continue

            normalized_permissions[module_id] = is_enabled

        if invalid_items:
            return error_response(
                "Invalid permissions",
                errors=invalid_items,
            )

        module_ids = set(normalized_permissions)

        modules = ModuleMaster.objects.in_bulk(module_ids)

        unknown_module_ids = sorted(module_ids - set(modules))

        if unknown_module_ids:
            return error_response(
                "Unknown module_id",
                module_ids=unknown_module_ids,
            )

        inactive_module_ids = sorted(
            module_id
            for module_id, module in modules.items()
            if not module.is_active
        )

        if inactive_module_ids:
            return error_response(
                "Inactive modules cannot receive permissions",
                module_ids=inactive_module_ids,
            )

        try:
            with transaction.atomic():
                for module_id, is_enabled in normalized_permissions.items():
                    RoleModulePermission.objects.update_or_create(
                        role=role,
                        module_id=module_id,
                        defaults={
                            "is_enabled": is_enabled,
                        },
                    )
        except IntegrityError:
            return error_response(
                "Permissions could not be saved because of a conflict",
                status=409,
            )

        return JsonResponse({
            "status": True,
            "message": "Permissions saved successfully",
            "saved_count": len(normalized_permissions),
        })

    # DELETE
    body = {}

    if request.body:
        body, error = read_json(request, allow_empty=True)

        if error:
            return error

    role = role_param or body.get("role") or request.GET.get("role")

    if not isinstance(role, str) or not role.strip():
        return error_response("Role is required")

    role = role.strip()

    deleted_count, _ = RoleModulePermission.objects.filter(
        role=role
    ).delete()

    return JsonResponse({
        "status": True,
        "message": f"Permissions for {role} reset successfully",
        "deleted_count": deleted_count,
    })


def _serialize_record(obj, request=None):
    """Helper to convert a model instance to a JSON-serializable dictionary."""
    image_url = None
    if obj.receiver_image:
        image_url = request.build_absolute_uri(obj.receiver_image.url) if request else obj.receiver_image.url

    return {
        'id': obj.id,
        'date': obj.date.isoformat() if obj.date else None,
        'DCNo': obj.DCNo,
        'jobno': obj.jobno,
        'trstype': obj.trstype,
        'wgt': str(obj.wgt) if obj.wgt is not None else None,
        'mtr': str(obj.mtr) if obj.mtr is not None else None,
        'rolls': obj.rolls,
        'qty'  : obj.qty,
        'bags': obj.bags,
        'username': obj.username,
        'latitude': str(obj.latitude) if obj.latitude is not None else None,
        'longitude': str(obj.longitude) if obj.longitude is not None else None,
        'concat_location' : str(obj.concat_location) if obj.concat_location is not None else None,
        'location': obj.location,
        'receiver_image': image_url,
        'received_at': obj.received_at.isoformat() if obj.received_at else None,
        'status': obj.status,
    }


def _extract_and_validate(data, files, is_update=False):
    """
    Validates types, required fields, and constraints.
    Returns (cleaned_data, errors).
    """
    errors = {}
    cleaned = {}

    # 1. Date (Required)
    if 'date' in data:
        parsed_date = parse_datetime(str(data['date']))
        if not parsed_date:
            errors['date'] = 'Invalid datetime format. Use ISO format (YYYY-MM-DDTHH:MM:SS).'
        else:
            cleaned['date'] = parsed_date
    elif not is_update:
        errors['date'] = 'Field "date" is required.'

    # 2. DCNo (Required, Integer)
    if 'DCNo' in data:
        try:
            cleaned['DCNo'] = int(data['DCNo'])
        except (ValueError, TypeError):
            errors['DCNo'] = 'Must be a valid integer.'
    elif not is_update:
        errors['DCNo'] = 'Field "DCNo" is required.'

    # 3. jobno (Required, max_length=50)
    if 'jobno' in data:
        val = str(data['jobno']).strip()
        if not val:
            errors['jobno'] = 'Field "jobno" cannot be blank.'
        elif len(val) > 50:
            errors['jobno'] = 'Maximum length is 50 characters.'
        else:
            cleaned['jobno'] = val
    elif not is_update:
        errors['jobno'] = 'Field "jobno" is required.'

    # 4. trstype (Required, max_length=50)
    if 'trstype' in data:
        val = str(data['trstype']).strip()
        if not val:
            errors['trstype'] = 'Field "trstype" cannot be blank.'
        elif len(val) > 50:
            errors['trstype'] = 'Maximum length is 50 characters.'
        else:
            cleaned['trstype'] = val
    elif not is_update:
        errors['trstype'] = 'Field "trstype" is required.'

    # 5. username (Required, Integer)
    if 'username' in data:
        try:
            cleaned['username'] = int(data['username'])
        except (ValueError, TypeError):
            errors['username'] = 'Must be a valid integer.'
    elif not is_update:
        errors['username'] = 'Field "username" is required.'

    # 6. wgt (Optional, Decimal max_digits=18, decimal_places=3)
    if 'wgt' in data:
        val = data['wgt']
        if val in [None, '']:
            cleaned['wgt'] = None
        else:
            try:
                dec = Decimal(str(val))
                cleaned['wgt'] = dec
            except (InvalidOperation, TypeError):
                errors['wgt'] = 'Must be a valid decimal number.'

    # 7. mtr (Optional, Decimal max_digits=18, decimal_places=2)
    if 'mtr' in data:
        val = data['mtr']
        if val in [None, '']:
            cleaned['mtr'] = None
        else:
            try:
                dec = Decimal(str(val))
                cleaned['mtr'] = dec
            except (InvalidOperation, TypeError):
                errors['mtr'] = 'Must be a valid decimal number.'

    # 8. rolls (Optional, Integer)
    if 'rolls' in data:
        val = data['rolls']
        if val in [None, '']:
            cleaned['rolls'] = None
        else:
            try:
                cleaned['rolls'] = int(val)
            except (ValueError, TypeError):
                errors['rolls'] = 'Must be a valid integer.'

    if 'qty' in data:
            val = data['qty']
            if val in [None, '']:
                cleaned['qty'] = None
            else:
                try:
                    cleaned['qty'] = float(val)
                except (ValueError, TypeError):
                    errors['qty'] = 'Must be a valid Float.'

    # 9. bags (Optional, max_length=50)
    if 'bags' in data:
        val = str(data['bags']).strip() if data['bags'] is not None else None
        if val and len(val) > 50:
            errors['bags'] = 'Maximum length is 50 characters.'
        else:
            cleaned['bags'] = val if val else None

    # 10. latitude & longitude (Optional Decimals)
    for coord in ['latitude', 'longitude']:
        if coord in data:
            val = data[coord]
            if val in [None, '']:
                cleaned[coord] = None
            else:
                try:
                    dec = Decimal(str(val))
                    cleaned[coord] = dec
                except (InvalidOperation, TypeError):
                    errors[coord] = f'Must be a valid decimal for {coord}.'

    # 11. Concatenated location and location text (Optional)
    for field, max_length in [('concat_location', 100), ('location', 500)]:
        if field in data:
            val = str(data[field]).strip() if data[field] is not None else None
            if val and len(val) > max_length:
                errors[field] = f'Maximum length is {max_length} characters.'
            else:
                cleaned[field] = val if val else None

    # 12. File upload: receiver_image
    if 'receiver_image' in files:
        uploaded_file = files['receiver_image']
        allowed_extensions = ['.jpg', '.jpeg', '.png', '.webp']
        if not any(uploaded_file.name.lower().endswith(ext) for ext in allowed_extensions):
            errors['receiver_image'] = 'Only image files (.jpg, .jpeg, .png, .webp) are allowed.'
        elif uploaded_file.size > 5 * 1024 * 1024:  # 5MB cap
            errors['receiver_image'] = 'File size must not exceed 5MB.'
        else:
            cleaned['receiver_image'] = uploaded_file

    # 13. status (Optional, Boolean)
    if 'status' in data:
        val = data['status']
        if isinstance(val, bool):
            cleaned['status'] = val
        elif isinstance(val, str):
            if val.lower() in ['true', '1']:
                cleaned['status'] = True
            elif val.lower() in ['false', '0']:
                cleaned['status'] = False
            else:
                errors['status'] = 'Must be a boolean value (true/false).'
        else:
            errors['status'] = 'Must be a boolean value (true/false).'

    return cleaned, errors


def _get_request_data_and_files(request):
    """Return form data and uploaded files for POST, PUT, and PATCH requests."""
    if request.content_type and 'application/json' in request.content_type:
        try:
            return json.loads(request.body), {}
        except json.JSONDecodeError:
            raise ValueError('Invalid JSON body.')

    if request.method in ['PUT', 'PATCH'] and request.content_type and request.content_type.startswith('multipart/'):
        try:
            data, files = MultiPartParser(
                request.META,
                request,
                request.upload_handlers,
                request.encoding,
            ).parse()
            return data.dict(), files
        except MultiPartParserError as exc:
            raise ValueError(f'Invalid multipart body: {exc}')

    return request.POST.dict(), request.FILES


@csrf_exempt
def dc_receiver_crud_api(request, record_id=None):
    """
    Single function handling CRUD:
    - GET /api/dc-receiver/           -> List all records
    - GET /api/dc-receiver/<id>/      -> Retrieve single record
    - POST /api/dc-receiver/          -> Create a record (supports multipart and application/json)
    - PUT/POST /api/dc-receiver/<id>/ -> Update a record
    - DELETE /api/dc-receiver/<id>/   -> Delete a record
    """
    # -------------------------------------------------------------
    # 1. READ / RETRIEVE (GET)
    # -------------------------------------------------------------
    if request.method == 'GET':
        rec_id = record_id or request.GET.get('id')
        if rec_id:
            try:
                record = Dc_Reciver_Verify.objects.get(id=rec_id)
                return JsonResponse({'status': 'success', 'data': _serialize_record(record, request)}, status=200)
            except Dc_Reciver_Verify.DoesNotExist:
                return JsonResponse({'status': 'error', 'message': 'Record not found.'}, status=404)

        # Optional query filters
        queryset = Dc_Reciver_Verify.objects.all().order_by('-DCNo', '-received_at')
        dc_no = request.GET.get('DCNo')
        job_no = request.GET.get('jobno')
        if dc_no:
            queryset = queryset.filter(DCNo=dc_no)
        if job_no:
            queryset = queryset.filter(jobno__icontains=job_no)

        records_data = [_serialize_record(rec, request) for rec in queryset]
        return JsonResponse({'status': 'success', 'count': len(records_data), 'data': records_data}, status=200)

    # -------------------------------------------------------------
    # 2. CREATE (POST)
    # -------------------------------------------------------------
    elif request.method == 'POST' and not record_id:
        try:
            payload, files = _get_request_data_and_files(request)
        except ValueError as exc:
            return JsonResponse({'status': 'error', 'message': str(exc)}, status=400)

        cleaned_data, errors = _extract_and_validate(payload, files, is_update=False)
        if errors:
            return JsonResponse({'status': 'error', 'errors': errors}, status=400)

        # A DC number may be reused for a different module/type, but not for
        # another receiver record in the same module/type.
        if Dc_Reciver_Verify.objects.filter(
            DCNo=cleaned_data['DCNo'],
            trstype=cleaned_data['trstype'],
        ).exists():
            return JsonResponse({
                'status': 'error',
                'errors': {'DCNo': 'This DC number already exists for this module.'},
            }, status=400)

        try:
            with transaction.atomic():
                instance = Dc_Reciver_Verify(**cleaned_data)
                instance.full_clean()
                instance.save()
            return JsonResponse({
                'status': 'success',
                'message': 'Record created successfully.',
                'data': _serialize_record(instance, request)
            }, status=201)
        except ValidationError as e:
            return JsonResponse({'status': 'error', 'errors': e.message_dict}, status=400)
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)

    # -------------------------------------------------------------
    # 3. UPDATE (PUT or POST with record_id)
    # -------------------------------------------------------------
    elif request.method in ['PUT', 'PATCH'] or (request.method == 'POST' and record_id):
        rec_id = record_id or request.GET.get('id')
        if not rec_id:
            return JsonResponse({'status': 'error', 'message': 'Missing record ID for update.'}, status=400)

        try:
            record = Dc_Reciver_Verify.objects.get(id=rec_id)
        except Dc_Reciver_Verify.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Record not found.'}, status=404)

        try:
            payload, files = _get_request_data_and_files(request)
        except ValueError as exc:
            return JsonResponse({'status': 'error', 'message': str(exc)}, status=400)

        cleaned_data, errors = _extract_and_validate(payload, files, is_update=True)
        if errors:
            return JsonResponse({'status': 'error', 'errors': errors}, status=400)

        duplicate_query = Dc_Reciver_Verify.objects.filter(
            DCNo=cleaned_data.get('DCNo', record.DCNo),
            trstype=cleaned_data.get('trstype', record.trstype),
        ).exclude(pk=record.pk)
        if duplicate_query.exists():
            return JsonResponse({
                'status': 'error',
                'errors': {'DCNo': 'This DC number already exists for this module.'},
            }, status=400)

        try:
            with transaction.atomic():
                for field, value in cleaned_data.items():
                    setattr(record, field, value)
                record.full_clean()
                record.save()
            return JsonResponse({
                'status': 'success',
                'message': 'Record updated successfully.',
                'data': _serialize_record(record, request)
            }, status=200)
        except ValidationError as e:
            return JsonResponse({'status': 'error', 'errors': e.message_dict}, status=400)
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)

    # -------------------------------------------------------------
    # 4. DELETE (DELETE)
    # -------------------------------------------------------------
    elif request.method == 'DELETE':
        rec_id = record_id or request.GET.get('id')
        if not rec_id:
            # Handle ID in JSON body if not in path/params
            if request.body:
                try:
                    payload = json.loads(request.body)
                    rec_id = payload.get('id')
                except json.JSONDecodeError:
                    pass

        if not rec_id:
            return JsonResponse({'status': 'error', 'message': 'Record ID is required for deletion.'}, status=400)

        try:
            record = Dc_Reciver_Verify.objects.get(id=rec_id)
            record.delete()
            return JsonResponse({'status': 'success', 'message': f'Record {rec_id} deleted successfully.'}, status=200)
        except Dc_Reciver_Verify.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Record not found.'}, status=404)
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=500)

    return JsonResponse({'status': 'error', 'message': f'Method {request.method} not allowed.'}, status=405)


@csrf_exempt
def dc_inch_verify_module_pre_api(request, id=None):

    # -------------------- GET --------------------
    if request.method == "GET":

        selected_id = id if id is not None else request.GET.get("id")

        if selected_id not in (None, ""):
            try:
                selected_id = int(selected_id)
                obj = DC_inch_Verify_module_pre.objects.get(id=selected_id)

                data = {
                    "id": obj.id,
                    "modules": obj.modules,
                    "status": obj.status,
                    "created_at": obj.created_at,
                    "updated_at": obj.updated_at,
                }

                return JsonResponse({
                    "status": True,
                    "message": "Module fetched successfully.",
                    "count": 1,
                    "data": data
                })

            except ValueError:
                return JsonResponse({
                    "status": False,
                    "message": "id must be an integer."
                }, status=400)

            except DC_inch_Verify_module_pre.DoesNotExist:
                return JsonResponse({
                    "status": False,
                    "message": "Module not found."
                }, status=404)

        queryset = DC_inch_Verify_module_pre.objects.all().order_by("-id")

        data = list(queryset.values(
            "id",
            "modules",
            "status",
            "created_at",
            "updated_at"
        ))

        return JsonResponse({
            "status": True,
            "message": "Modules fetched successfully.",
            "count": len(data),
            "data": data
        })

    # -------------------- POST --------------------
    elif request.method == "POST":

        try:
            body = json.loads(request.body.decode("utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            return JsonResponse({
                "status": False,
                "message": "Invalid JSON format."
            }, status=400)

        modules = body.get("modules")
        status_value = body.get("status", False)

        if not modules or not isinstance(modules, str) or not modules.strip():
            return JsonResponse({
                "status": False,
                "message": "modules is required."
            }, status=400)

        if not isinstance(status_value, bool):
            return JsonResponse({
                "status": False,
                "message": "status must be a boolean."
            }, status=400)

        if len(modules.strip()) > 100:
            return JsonResponse({
                "status": False,
                "message": "modules cannot exceed 100 characters."
            }, status=400)

        obj = DC_inch_Verify_module_pre.objects.create(
            modules=modules.strip(),
            status=status_value
        )

        return JsonResponse({
            "status": True,
            "message": "Module created successfully.",
            "data": {
                "id": obj.id,
                "modules": obj.modules,
                "status": obj.status,
                "created_at": obj.created_at,
                "updated_at": obj.updated_at
            }
        }, status=201)

    # -------------------- PUT / PATCH --------------------
    elif request.method in ["PUT", "PATCH"]:

        selected_id = id if id is not None else request.GET.get("id")

        if selected_id in (None, ""):
            return JsonResponse({
                "status": False,
                "message": "id is required for update."
            }, status=400)

        try:
            selected_id = int(selected_id)
            obj = DC_inch_Verify_module_pre.objects.get(id=selected_id)

        except ValueError:
            return JsonResponse({
                "status": False,
                "message": "id must be an integer."
            }, status=400)

        except DC_inch_Verify_module_pre.DoesNotExist:
            return JsonResponse({
                "status": False,
                "message": "Module not found."
            }, status=404)

        try:
            body = json.loads(request.body.decode("utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            return JsonResponse({
                "status": False,
                "message": "Invalid JSON format."
            }, status=400)

        if "modules" in body:

            modules = body["modules"]

            if not isinstance(modules, str) or not modules.strip():
                return JsonResponse({
                    "status": False,
                    "message": "modules must be a non-empty string."
                }, status=400)

            if len(modules.strip()) > 100:
                return JsonResponse({
                    "status": False,
                    "message": "modules cannot exceed 100 characters."
                }, status=400)

            obj.modules = modules.strip()

        if "status" in body:

            status_value = body["status"]

            if not isinstance(status_value, bool):
                return JsonResponse({
                    "status": False,
                    "message": "status must be a boolean."
                }, status=400)

            obj.status = status_value

        obj.save()

        return JsonResponse({
            "status": True,
            "message": "Module updated successfully.",
            "data": {
                "id": obj.id,
                "modules": obj.modules,
                "status": obj.status,
                "created_at": obj.created_at,
                "updated_at": obj.updated_at
            }
        })

    # -------------------- DELETE --------------------
    elif request.method == "DELETE":

        selected_id = id if id is not None else request.GET.get("id")

        if selected_id in (None, ""):
            return JsonResponse({
                "status": False,
                "message": "id is required for delete."
            }, status=400)

        try:
            selected_id = int(selected_id)
            obj = DC_inch_Verify_module_pre.objects.get(id=selected_id)

        except ValueError:
            return JsonResponse({
                "status": False,
                "message": "id must be an integer."
            }, status=400)

        except DC_inch_Verify_module_pre.DoesNotExist:
            return JsonResponse({
                "status": False,
                "message": "Module not found."
            }, status=404)

        obj.delete()

        return JsonResponse({
            "status": True,
            "message": "Module deleted successfully.",
            "data": {
                "id": selected_id
            }
        })
    
    # -------------------- INVALID METHOD --------------------
    else:
        return JsonResponse({
            "status": False,
            "message": "Method not allowed. Use GET, POST, PUT, PATCH, or DELETE."
        }, status=405)


def acc_inward_verification(request):
    jobno = (request.GET.get("jobno") or "").strip()
    supplier = (request.GET.get("supplierdcno") or "").strip()
    supplier_name = (request.GET.get("name") or "").strip()
    date = (request.GET.get("date") or "").strip()
    pono = (request.GET.get("pono") or "").strip()
    billno = (request.GET.get("billno") or "").strip()

    queryset = ViewAccinwardVerification.objects.using("test").all()

    # Common date formatter
    def format_date(value):
        if not value:
            return "-"

        if isinstance(value, (datetime, date_type)):
            return value.strftime("%d-%m-%Y")

        if isinstance(value, str):
            try:
                return datetime.fromisoformat(
                    value.strip()
                ).strftime("%d-%m-%Y")
            except ValueError:
                return value

        return str(value)

    # 1. DETAIL MODE
    if jobno or supplier or supplier_name or pono or billno or date:

        if supplier_name:
            queryset = queryset.filter(name=supplier_name)

        if jobno:
            queryset = queryset.filter(jobno=jobno)

        if supplier:
            queryset = queryset.filter(supplierdcno=supplier)

        if pono:
            queryset = queryset.filter(pono=pono)

        if billno:
            queryset = queryset.filter(billno=billno)

        if date:
            try:
                if "-" in date and len(date.split("-")[0]) == 2:
                    date = datetime.strptime(
                        date, "%d-%m-%Y"
                    ).date()
                else:
                    date = datetime.strptime(
                        date, "%Y-%m-%d"
                    ).date()

                date_field = queryset.model._meta.get_field("date")

                if date_field.get_internal_type() == "DateTimeField":
                    queryset = queryset.filter(date__date=date)
                else:
                    queryset = queryset.filter(date=date)

            except ValueError:
                return JsonResponse({
                    "status": False,
                    "message": "Invalid date format",
                    "data": [],
                }, status=400)

        data = list(queryset.values())

        for row in data:
            row["date"] = format_date(row.get("date"))
            row["podate"] = format_date(row.get("podate"))
            row["billdate"] = format_date(row.get("billdate"))

        return JsonResponse({
            "status": True,
            "message": "Success",
            "count": len(data),
            "data": data,
        })

    # 2. OPTIONS MODE
    model_fields = {
        f.name for f in ViewAccinwardVerification._meta.get_fields()
    }

    option_fields = [
        f for f in (
            "name",
            "pono",
            "jobno",
            "podate",
            "date",
            "poyear",
            "POyear",
            "POYear",
        )
        if f in model_fields
    ]

    po_options = (
        queryset
        .values(*option_fields)
        .distinct()
        .order_by("-pono")
    )

    data = []
    seen = set()

    for opt in po_options:
        name = str(opt.get("name") or "").strip()
        po_val = str(opt.get("pono") or "").strip()
        job_val = str(opt.get("jobno") or "").strip()

        # Separate inward date and PO date
        inward_date = format_date(opt.get("date"))
        po_date = format_date(opt.get("podate"))

        poyear_val = str(
            opt.get("poyear")
            or opt.get("POyear")
            or opt.get("POYear")
            or ""
        ).strip()

        # Include dates to prevent missing inward records
        key = (
            name,
            po_val,
            job_val,
            inward_date,
            po_date,
            poyear_val,
        )

        if key in seen:
            continue

        seen.add(key)

        data.append({
            "name": name,
            "pono": po_val,
            "date": inward_date,
            "jobno": job_val,
            "podate": po_date,
            "poyear": poyear_val,
        })

    return JsonResponse({
        "status": True,
        "message": "Success",
        "count": len(data),
        "data": data,
    })

def acc_bill(request):
    try:
        bill_no = (request.GET.get("BillNo") or "").strip()
        po_no = (request.GET.get("PONo") or "").strip()
        po_year = (request.GET.get("poyear") or "").strip()
        company_id = (request.GET.get("pocompanyid") or "").strip()

        # Prevent full table dump on empty request
        if not bill_no and not po_no:
            return JsonResponse({
                "status": "success",
                "count": 0,
                "data": [],
            }, safe=False)

        queryset = ViewAccBillDetails.objects.using("test").all()

        if bill_no:
            queryset = queryset.filter(billno__icontains=bill_no)

        if po_no:
            if not po_no.isdigit():
                return JsonResponse({
                    "status": "error",
                    "message": "Invalid PONo. Must be a number.",
                }, status=400)
            queryset = queryset.filter(pono=int(po_no))

        if po_year:
            queryset = queryset.filter(poyear=po_year)

        if company_id and company_id.isdigit():
            queryset = queryset.filter(pocompanyid=int(company_id))

        data = list(
            queryset.values(
                "slno",
                "name",
                "pono",
                "pocompanyid",
                "poyear",
                "billno",
                "billdate",
                "gst",
                "bpquantity",
                "billrate",
                "billvalue",
            )
        )

        return JsonResponse({
            "status": "success",
            "count": len(data),
            "data": data,
        }, safe=False)

    except Exception as e:
        return JsonResponse({
            "status": "error",
            "message": str(e),
        }, status=500)


FIELDS = (
    "id",
    "unit_code",
    "unit_name",
    "campus",
    "floor_place",
    "status",
    "created_at",
    "updated_at",
)


def _error(message, status=400, **extra):
    return JsonResponse({"success": False, "message": message, **extra}, status=status)


def _serialize(record):
    return {field: getattr(record, field) for field in FIELDS}


def _validate_payload(body, instance=None):
    def get_val(key, default=None):
        fallback = getattr(instance, key) if instance else default
        return body.get(key, fallback)

    unit_code = get_val("unit_code")
    unit_name = get_val("unit_name")
    campus = get_val("campus")
    floor_place = get_val("floor_place")
    status = get_val("status", True)

    if unit_code is None or unit_code == "":
        return None, _error("Unit code is required")
    if isinstance(unit_code, bool) or not isinstance(unit_code, (int, str)):
        return None, _error("Unit code must be an integer")
    try:
        unit_code = int(unit_code)
    except (ValueError, TypeError):
        return None, _error("Invalid unit code")

    if not isinstance(unit_name, str) or not unit_name.strip():
        return None, _error("Unit name is required")
    if not isinstance(campus, str) or not campus.strip():
        return None, _error("Campus name is required")
    if not isinstance(floor_place, str) or not floor_place.strip():
        return None, _error("Floor is required")
    if not isinstance(status, bool):
        return None, _error("Status must be true or false")

    unit_name = unit_name.strip()
    campus = campus.strip()
    floor_place = floor_place.strip()

    if campus not in Unit_Campaus_Master.Campus.values:
        return None, _error("Campus must be Inside or Outside")
    if floor_place not in Unit_Campaus_Master.Floor.values:
        return None, _error("Invalid floor selection")

    duplicates = Unit_Campaus_Master.objects.filter(
        unit_name__iexact=unit_name,
        campus__iexact=campus,
        floor_place__iexact=floor_place,
    )
    if instance:
        duplicates = duplicates.exclude(id=instance.id)
    if duplicates.exists():
        return None, _error("Unit, campus and floor already exist", status=409)

    return {
        "unit_code": unit_code,
        "unit_name": unit_name,
        "campus": campus,
        "floor_place": floor_place,
        "status": status,
    }, None


@require_http_methods(["GET", "POST", "PUT", "DELETE"])
def unit_campus_master(request, id=None):
    try:
        if request.method == "GET":
            if id is not None:
                record = Unit_Campaus_Master.objects.get(id=id)
                return JsonResponse({"success": True, "data": _serialize(record)})

            records = list(
                Unit_Campaus_Master.objects.all().order_by("-id").values(*FIELDS)
            )
            return JsonResponse({"success": True, "count": len(records), "data": records})

        if request.method == "POST":
            if id is not None:
                return _error("Use the collection URL to create a record")

            body = json.loads(request.body)
            if not isinstance(body, dict):
                return _error("Expected a JSON object")

            cleaned, err = _validate_payload(body)
            if err:
                return err

            record = Unit_Campaus_Master(**cleaned)
            record.full_clean()
            record.save()

            return JsonResponse(
                {
                    "success": True,
                    "message": "Record created successfully",
                    "id": record.id,
                    "data": _serialize(record),
                },
                status=201,
            )

        if request.method == "PUT":
            if id is None:
                return _error("ID is required for update")

            record = Unit_Campaus_Master.objects.get(id=id)
            body = json.loads(request.body)
            if not isinstance(body, dict) or not body:
                return _error("Expected a non-empty JSON object")

            cleaned, err = _validate_payload(body, instance=record)
            if err:
                return err

            for field, value in cleaned.items():
                setattr(record, field, value)
            record.full_clean()
            record.save()

            return JsonResponse(
                {
                    "success": True,
                    "message": "Record updated successfully",
                    "id": record.id,
                    "data": _serialize(record),
                }
            )

        if request.method == "DELETE":
            if id is None:
                return _error("ID is required for delete")

            Unit_Campaus_Master.objects.get(id=id).delete()
            return JsonResponse({"success": True, "message": "Record deleted successfully"})

    except Unit_Campaus_Master.DoesNotExist:
        return _error("Record not found", status=404)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return _error("Invalid JSON format")
    except ValidationError as e:
        errors = e.message_dict if hasattr(e, "message_dict") else e.messages
        return _error("Validation failed", errors=errors)
    except IntegrityError:
        return _error("Database constraint violation", status=409)


def unit_master_details(request, unitcode=None):

    queryset = MasUnit.objects.using('main')

    # GET Single Unit
    if unitcode is not None:
        record = queryset.filter(
            unitcode=unitcode
        ).values().first()

        if record is None:
            return JsonResponse({
                "success": False,
                "message": "Unit not found"
            }, status=404)

        return JsonResponse({
            "success": True,
            "data": record
        }, status=200)

    # GET All Units
    records = list(
        queryset.order_by('unitcode').values()
    )

    return JsonResponse({
        "success": True,
        "count": len(records),
        "data": records
    }, status=200)


@require_GET
def goods_vehicle_list(request):
    qs = (
        VueVech.objects.using("test")
        .annotate(mcno_clean=Trim("mcno"))
        .filter(
            identityid__isnull=False,
            mcno__isnull=False,
            mcno_clean__startswith="VH/4W/",
        )
        .exclude(mcno_clean="")
        .exclude(mcno_clean__iendswith="1111")
    )

    data = list(
        qs.values("identityid", "mcno")
        .distinct()
        .order_by("mcno")
    )

    return JsonResponse(data, safe=False)

def master_supplier(request):
    try:
        exclude_filter = Q(clean_name__istartswith='z')

        for i in range(10):
            exclude_filter |= Q(clean_name__startswith=str(i))

        queryset = Msuppliers.objects.using('test').alias(
            clean_name=LTrim('name')
        ).exclude(
            exclude_filter & ~Q(id__in=[11480, 1228, 11297])
        )

        code = request.GET.get('suppliercode')
        name = request.GET.get('suppliername')

        if code:
            queryset = queryset.filter(code__icontains=code)

        if name:
            queryset = queryset.filter(name__icontains=name)

        records = list(queryset.order_by('name').values())

        return JsonResponse({
            "success": True,
            "count": len(records),
            "data": records
        })

    except Exception as e:
        return JsonResponse({
            "success": False,
            "message": str(e)
        }, status=500)


def driver_staff_details(request):
    try:
        queryset = Mstaffdtls.objects.using('default').filter(
            Q(designation__icontains='Driver') |
            Q(designation__icontains='Electrical Superintendent'),
            status='Working'
        )

        staffcode = request.GET.get('staffcode')
        staffname = request.GET.get('staffname')

        if staffcode:
            queryset = queryset.filter(code=staffcode)

        if staffname:
            queryset = queryset.filter(name__icontains=staffname)

        records = list(queryset.order_by('name').values(
            'code', 'name', 'dept', 'designation', 'mobile', 'status'
        ))

        return JsonResponse({
            "success": True,
            "count": len(records),
            "data": records
        })

    except Exception:
        return JsonResponse({
            "success": False,
            "message": "Unable to fetch staff details"
        }, status=500)