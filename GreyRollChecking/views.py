from django.shortcuts import render

from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.db import IntegrityError, transaction
from django.http import JsonResponse
import json
from datetime import date
from django.db.models import OuterRef, Subquery, Q
from .models import EmpDetails, Details, Image, Defect, CoraRollcheck


# Create your views here.
@csrf_exempt
@require_http_methods(["GET", "POST", "DELETE"])
def GreyRoll_Employee_Details(request):

    if request.method == "GET":
        today = date.today()

        queryset = EmpDetails.objects.using("default").filter(
            date__date=today
        )

        machine_id = request.GET.get("machine_id")
        if machine_id:
            queryset = queryset.filter(machine_id=machine_id)

        latest = queryset.filter(
            machine_id=OuterRef("machine_id")
        ).order_by("-date", "-sl")

        data = list(
            queryset.filter(
                sl=Subquery(latest.values("sl")[:1])
            ).values(
                "sl", "machine_id", "c_code", "c_name",
                "h_code", "h_name", "date"
            ).order_by("machine_id")
        )

        for row in data:
            if row["date"]:
                row["date"] = row["date"].isoformat()

        return JsonResponse(data, safe=False)

    if request.method == "DELETE":
        try:
            body = json.loads(request.body)
            sl = body.get("sl")

            if not sl:
                return JsonResponse({
                    "error": "sl is required"
                }, status=400)

            today = date.today()

            obj = EmpDetails.objects.using("default").filter(
                sl=sl,
                date__date=today
            ).first()

            if not obj:
                return JsonResponse({
                    "message": "Allocation record not found"
                }, status=404)

            obj.delete(using="default")

            return JsonResponse({
                "message": "Allocation deleted successfully",
                "deleted": True,
                "sl": sl
            }, status=204)

        except json.JSONDecodeError:
            return JsonResponse({
                "error": "Invalid JSON body"
            }, status=400)

    try:
        body = json.loads(request.body)

        machine_id = body.get("machine_id")
        c_code = body.get("c_code")
        h_code = body.get("h_code")

        if not machine_id or not c_code:
            return JsonResponse({
                "error": "machine_id and checker_code are required"
            }, status=400)

        if h_code and c_code == h_code:
            return JsonResponse({
                "error": "Checker and helper cannot be the same employee.",
                "saved": False
            }, status=400)

        busy = EmpDetails.objects.using("default").filter(
            date__date=date.today()
        ).exclude(
            machine_id=machine_id
        ).filter(
            Q(c_code__in=[c_code, h_code]) |
            Q(h_code__in=[c_code, h_code])
        ).exists()

        if busy:
            return JsonResponse({
                "error": "Checker or Helper already allocated to another machine.",
                "saved": False
            }, status=400)        
        
        checker_busy = Details.objects.using("default").filter(
            Q(empid_checker=c_code) | Q(empid_helper=c_code), submit=0
        ).exclude(
            mach_id=machine_id
        ).exists()

        if checker_busy:
            return JsonResponse({
                "error": f"Checker {c_code} is already working on another machine.",
                "saved": False
            }, status=400)

        if h_code:

            helper_busy = Details.objects.using("default").filter(
                Q(empid_checker=h_code) | Q(empid_helper=h_code), submit=0
            ).exclude(
                mach_id=machine_id
            ).exists()

            if helper_busy:
                return JsonResponse({
                    "error": f"Helper {h_code} is already working on another machine.",
                    "saved": False
                }, status=400)

        today = date.today()

        obj = EmpDetails.objects.using("default").filter(
            machine_id=machine_id,
            date__date=today
        ).order_by("-date", "-sl").first()

        if obj:
            obj.c_code = c_code
            obj.c_name = body.get("c_name")
            obj.h_code = h_code or None
            obj.h_name = body.get("h_name") or None

            obj.save(
                using="default",
                update_fields=[
                    "c_code", "c_name",
                    "h_code", "h_name"
                ]
            )

            return JsonResponse({
                "message": "Allocation updated successfully",
                "saved": True,
                "updated": True,
                "sl": obj.sl
            }, status=200)

        # New checker allocation - create new record
        obj = EmpDetails.objects.using("default").create(
            machine_id=machine_id,
            c_code=c_code,
            c_name=body.get("c_name"),
            h_code=body.get("h_code") or None,
            h_name=body.get("h_name") or None
        )

        return JsonResponse({
            "message": "New allocation saved successfully",
            "saved": True,
            "updated": False,
            "sl": obj.sl
        }, status=200)

    except json.JSONDecodeError:
        return JsonResponse({
            "error": "Invalid JSON body"
        }, status=400)

def GreyRoll_Checking(request):
    rlno = request.GET.get('rlno')
    jobno = request.GET.get('jobno')
    checkerid = request.GET.get('checkerid')
    helperid = request.GET.get('helperid')

    queryset = CoraRollcheck.objects.using('demo').all()

    if rlno and jobno:

        rlno = rlno.strip()
        jobno = jobno.strip()

        # Check whether the requested roll is already assigned
        detail = Details.objects.using("default").filter(
            rlno=rlno,
            jobno=jobno
        ).first()

        # Normalize employee IDs
        current_checker = str(checkerid or '').strip()
        current_helper = str(helperid or '').strip()

        if detail and detail.submit != 1:

            assigned_checker = str(detail.empid_checker or '').strip()
            assigned_helper = str(detail.empid_helper or '').strip()

            if (
                assigned_checker != current_checker or
                assigned_helper != current_helper
            ):
                return JsonResponse({
                    "status": "Roll Already Allocated",
                    "message": "This roll is already allocated to another checker/helper.",
                    "data": []
                })

        # Employee IDs sent from React
        employee_ids = [
            emp.strip()
            for emp in [checkerid, helperid]
            if emp and emp.strip()
        ]

        # Check employees assigned to another unfinished roll
        if employee_ids:

            busy_records = Details.objects.using("default").filter(
                Q(submit=0) | Q(submit__isnull=True)
            ).exclude(
                rlno=rlno,
                jobno=jobno
            )

            conflict = busy_records.filter(
                Q(empid_checker__in=employee_ids) |
                Q(empid_helper__in=employee_ids)
            ).first()

            if conflict:
                return JsonResponse({
                    "status": "Employee Already Checking Another Roll",
                    "message": (
                        f"Roll {conflict.rlno} / Job {conflict.jobno} "
                        "is still in progress."
                    ),
                    "data": []
                })

        # Determine current roll status
        if detail:
            if detail.submit == 1:
                status = "Roll Already Scanning"
            else:
                status = "Roll Checking Progress"
        else:
            status = "Ready to Roll Checking"

        queryset = queryset.filter(
            rlno=rlno,
            jobno=jobno
        )

        data = list(queryset.order_by("-year").values())

        return JsonResponse({
            "status": status,
            "data": data
        })

    elif rlno:
        queryset = queryset.filter(rlno=rlno.strip())

        if not queryset.exists():
            return JsonResponse({
                "status": "Roll Number Not Found",
                "data": []
            })
        
        data = list(queryset.order_by("-year").values('rlno', 'jobno'))

        result = []
        for item in data:
            detail = Details.objects.using("default").filter(rlno=item['rlno'], jobno=item['jobno']).values('submit').first()

            if detail:
                if detail['submit'] == 1:
                    status = "Roll Already Scanning"
                else:
                    status = "Roll Checking Progress"
            else:
                status = "Ready to Roll Checking"
                
            item['status'] = status
            result.append(item)

        data = result

    else:
        data = list(queryset.order_by("-year").values())

    return JsonResponse(data, safe=False)

@csrf_exempt
@require_http_methods(["GET", "POST", "PUT"])
def GreyRollChecking_Details(request):

    if request.method == "GET":
        rlno = request.GET.get("rlno")
        mach_id = request.GET.get("mach_id")
        today = date.today()

        queryset = Details.objects.using("default").all()

        if rlno:
            queryset = queryset.filter(rlno=rlno.strip())

        if mach_id:
            queryset = queryset.filter(mach_id=mach_id.strip(), submit=False, date__date=today)

        data = list(queryset.values().order_by("-date"))

        for obj in data:
            if obj.get("date"):
                obj["date"] = obj["date"].isoformat()

        return JsonResponse(data, safe=False)

    body = json.loads(request.body)

    if request.method == "POST":
        rlno = body.get("rlno")
        jobno = body.get("jobno")

        if not rlno or not jobno:
            return JsonResponse(
                {"error": "rlno and jobno are required"},
                status=400
            )

        if Details.objects.using("default").filter(
            rlno=rlno, jobno=jobno
        ).exists():
            return JsonResponse(
                {"error": "Roll number already exists"},
                status=409
            )

        fields = [
            'empid_checker', 'checker_name', 'empid_helper', 'helper_name', 'mach_id', 'jobno', 'g_gsm', 'a_dia', 
            'remark', 'timer', 'submit', 'submit_date','tpoints', 'grade'
        ]

        values = {
            field: body[field]
            for field in fields
            if field in body
        }

        try:
            with transaction.atomic(using="default"):
                obj = Details.objects.using("default").create(
                    rlno=rlno,
                    **values
                )
        except IntegrityError:
            return JsonResponse(
                {"error": "This rlno and jobno combination already exists"},
                status=409
            )

        return JsonResponse({
            "message": "Created successfully",
            "rlno": obj.rlno
        }, status=201)

    if request.method == "PUT":
        rlno = body.get("rlno")
        jobno = body.get("jobno")

        if not rlno or not jobno:
            return JsonResponse(
                {"error": "rlno and jobno are required"},
                status=400
            )

        try:
            obj = Details.objects.using("default").get(
                rlno=rlno, jobno=jobno
            )
        except Details.DoesNotExist:
            return JsonResponse(
                {"error": "Roll number not found"},
                status=404
            )

        fields = [
            'remark', 'timer', 'submit', 'submit_date',
            'g_gsm', 'a_dia', 'tpoints', 'grade'
        ]

        for field in fields:
            if field in body:
                setattr(obj, field, body[field])

        obj.save(using="default", update_fields=[
            field for field in fields if field in body
        ] or ["submit"])

        return JsonResponse({
            "message": "Updated successfully",
            "rlno": obj.rlno,
            "jobno": obj.jobno
        })

@csrf_exempt
@require_http_methods(["GET", "POST"])
def GreyRollChecking_ImageUpload(request):

    if request.method == 'GET':

        queryset = Image.objects.select_related('checking_detail').all().order_by('-sl')

        rlno = request.GET.get('rlno')
        jobno = request.GET.get('jobno')

        if rlno:
            queryset = queryset.filter(checking_detail__rlno=rlno)

        if jobno:
            queryset = queryset.filter(checking_detail__jobno=jobno)

        data = []

        for obj in queryset:
            data.append({
                'sl': obj.sl,
                'checking_detail_id': obj.checking_detail_id,
                'rlno': obj.checking_detail.rlno,
                'jobno': obj.checking_detail.jobno,
                'image': request.build_absolute_uri(obj.image.url)
                if obj.image else None,
            })

        return JsonResponse(data, safe=False)
    
    elif request.method == 'POST':

        rlno = request.POST.get('rlno')
        jobno = request.POST.get('jobno')
        image = request.FILES.get('image')

        if not rlno or not jobno or not image:
            return JsonResponse(
                {'error': 'rlno, jobno, and image are required'},
                status=400
            )

        try:

            detail = Details.objects.get(
                rlno=rlno,
                jobno=jobno
            )

            obj = Image.objects.using('default').create(
                checking_detail=detail,
                image=image
            )

            return JsonResponse({
                'message': 'Image uploaded successfully',
                'sl': obj.sl,
                'checking_detail_id': obj.checking_detail_id,
                'rlno': detail.rlno,
                'jobno': detail.jobno,
                'image': request.build_absolute_uri(obj.image.url)
            }, status=201)

        except Exception as e:
            return JsonResponse(
                {'error': str(e)},
                status=500
            )

@csrf_exempt
def GreyRollChecking_Defect(request):

    if request.method == 'GET':
        rlno = request.GET.get('rlno')
        jobno = request.GET.get('jobno')

        qs = Defect.objects.select_related('checking_detail').all()

        if rlno:
            qs = qs.filter(checking_detail__rlno=rlno)

        if jobno:
            qs = qs.filter(checking_detail__jobno=jobno)

        return JsonResponse(
            list(qs.values(
                'sl',
                'checking_detail_id',
                'checking_detail__rlno',
                'checking_detail__jobno',
                'defectcode',
                'defectname',
                'points',
                'holes',
                'inches',
                'counts',
                'tcounts',
                'meter',
                'tpoints',
                'entrytype',
                'date'
            )),
            safe=False
        )

    try:
        data = json.loads(request.body or '{}')
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON'}, status=400)

    if request.method == 'POST':

        try:
            detail = Details.objects.get(
                rlno=data['rlno'],
                jobno=data.get('jobno'),
            )

            obj = Defect.objects.create(
                checking_detail=detail,
                defectcode=data['defectcode'],
                defectname=data['defectname'],
                points=data.get('points'),
                holes=data.get('holes'),
                inches=data.get('inches'),
                counts=data.get('counts'),
                tcounts=data.get('tcounts'),
                meter=data.get('meter'),
                tpoints=data.get('tpoints'),
                entrytype=data.get('entrytype')
            )
            return JsonResponse({'message': 'Roll checking defect created successfully', 'sl': obj.sl}, status=201)

        except KeyError as e:
            return JsonResponse({'error': f'Missing field: {e.args[0]}'}, status=400)

    if request.method == 'PUT':
        sl = data.get('sl') or request.GET.get('sl')

        if not sl:
            return JsonResponse({'error': 'sl is required'}, status=400)

        try:
            obj = Defect.objects.get(sl=sl)
        except Defect.DoesNotExist:
            return JsonResponse({'error': 'Record not found'}, status=404)

        for field in [
            'defectcode', 'inches', 'counts', 'entrytype',
            'defectname', 'points', 'tpoints', 'tcounts', 'holes', 'meter'
        ]:
            if field in data:
                setattr(obj, field, data[field])

        try:
            obj.save()
            return JsonResponse({'message': 'Updated'})
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

    if request.method == 'DELETE':
        sl = data.get('sl') or request.GET.get('sl')

        if not sl:
            return JsonResponse({'error': 'sl is required'}, status=400)

        deleted, _ = Defect.objects.filter(sl=sl).delete()

        if not deleted:
            return JsonResponse({'error': 'Record not found'}, status=404)

        return JsonResponse({'message': 'Deleted'})

    return JsonResponse({'error': 'Method not allowed'}, status=405)