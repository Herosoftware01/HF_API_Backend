from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods, require_POST
from django.http.multipartparser import MultiPartParser
from django.db import IntegrityError, transaction
import json
import os, re
import uuid
from django.conf import settings
from django.http import JsonResponse
from datetime import date
from django.db.models import OuterRef, Subquery, Q

from .models import RollEmployee, RollEmpDetails, RollChecking, RollCheckingDetails, RollCheckingDefect, MistakeMaster, DefectCategory, DefectMaster, RollCheckingImage

def Roll_Employee(request):

    queryset = RollEmployee.objects.using('main').all().values()
    data = list(queryset)

    for obj in data:
        raw_path = obj.get('photo')

        if raw_path:
            filename = raw_path.replace('\\', '/').split('/')[-1]
            obj['photo'] = f"https://hfapi.herofashion.com/staff_images/{filename}"
        else:
            obj['photo'] = ""

    return JsonResponse(data, safe=False)


@csrf_exempt
@require_http_methods(["GET", "POST", "DELETE"])
def Roll_Employee_Details(request):

    if request.method == "GET":
        today = date.today()

        queryset = RollEmpDetails.objects.using("default").filter(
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

            obj = RollEmpDetails.objects.using("default").filter(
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

        busy = RollEmpDetails.objects.using("default").filter(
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
        
        checker_busy = RollCheckingDetails.objects.using("default").filter(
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

            helper_busy = RollCheckingDetails.objects.using("default").filter(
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

        obj = RollEmpDetails.objects.using("default").filter(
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
        obj = RollEmpDetails.objects.using("default").create(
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


def Roll_Checking(request):
    rlno = request.GET.get('rlno')
    dc = request.GET.get('dc')
    colour = request.GET.get('colour')
    checkerid = request.GET.get('checkerid')
    helperid = request.GET.get('helperid')

    queryset = RollChecking.objects.using('demo').all()

    if rlno and dc and colour:

        # Check RollCheckingDetails table
        detail = RollCheckingDetails.objects.using("default").filter(rlno=rlno.strip(), dcno=dc.strip(), colour=colour.strip()).first()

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

            busy_records = RollCheckingDetails.objects.using("default").filter(
                Q(submit=0) | Q(submit__isnull=True)
            ).exclude(
                rlno=rlno,
                dcno=dc,
                colour=colour
            )

            conflict = busy_records.filter(
                Q(empid_checker__in=employee_ids) |
                Q(empid_helper__in=employee_ids)
            ).first()

            if conflict:
                return JsonResponse({
                    "status": "Employee Already Checking Another Roll",
                    "message": (
                        f"Roll {conflict.rlno} / DcNo {conflict.dcno} / Colour {conflict.colour} "
                        "is still in progress."
                    ),
                    "data": []
                })
            
        if detail:
            if detail.submit == 1:
                status = "Roll Already Scanning"
            else:
                status = "Roll Checking Progress"
        else:
            status = "Ready to Roll Checking"

        queryset = queryset.filter(rlno=rlno.strip(), dc=dc.strip(), colour=colour.strip())
        data = list(queryset.order_by("-dt").values())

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
        
        data = list(queryset.order_by("-dt").values('rlno', 'dc', 'colour'))

        # Exclude records already submitted
        # filtered_data = []
        # for item in data:
        #     detail = RollCheckingDetails.objects.using("default").filter(rlno=item['rlno'], dcno=item['dc'], colour=item['colour'], submit=1).exists()

        #     if not detail:
        #         filtered_data.append(item)

        # data = filtered_data

        result = []
        for item in data:
            detail = RollCheckingDetails.objects.using("default").filter(rlno=item['rlno'], dcno=item['dc'], colour=item['colour']).values('submit').first()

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
        data = list(queryset.order_by("-dt").values())

    return JsonResponse(data, safe=False)


@csrf_exempt
@require_http_methods(["GET", "POST", "PUT"])
def RollChecking_Details(request):

    if request.method == "GET":
        rlno = request.GET.get("rlno")
        mach_id = request.GET.get("mach_id")
        today = date.today()

        queryset = RollCheckingDetails.objects.using("default").all()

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
        dcno = body.get("dcno")
        colour = body.get("colour")

        if not rlno or not dcno or not colour:
            return JsonResponse(
                {"error": "rlno, dcno, and colour are required"},
                status=400
            )

        if RollCheckingDetails.objects.using("default").filter(
            rlno=rlno, dcno=dcno, colour=colour
        ).exists():
            return JsonResponse(
                {"error": "Roll number already exists"},
                status=409
            )

        fields = [
            'empid_checker', 'checker_name', 'empid_helper', 'helper_name',
            'mach_id', 'colour', 'dcno', 'meter', 'a_gsm', 'f_dia', 
            'remark', 'timer', 'submit', 'submit_date','tpoints', 'grade'
        ]

        values = {
            field: body[field]
            for field in fields
            if field in body
        }

        try:
            with transaction.atomic(using="default"):
                obj = RollCheckingDetails.objects.using("default").create(
                    rlno=rlno,
                    **values
                )
        except IntegrityError:
            return JsonResponse(
                {"error": "This rlno, dcno and colour combination already exists"},
                status=409
            )

        return JsonResponse({
            "message": "Created successfully",
            "rlno": obj.rlno
        }, status=201)

    if request.method == "PUT":
        rlno = body.get("rlno")
        dcno = body.get("dcno")
        colour = body.get("colour")

        if not rlno or not dcno or not colour:
            return JsonResponse(
                {"error": "rlno, dcno, and colour are required"},
                status=400
            )

        try:
            obj = RollCheckingDetails.objects.using("default").get(
                rlno=rlno, dcno=dcno, colour=colour
            )
        except RollCheckingDetails.DoesNotExist:
            return JsonResponse(
                {"error": "Roll number not found"},
                status=404
            )

        fields = [
            'remark', 'timer', 'submit', 'submit_date',
            'a_gsm', 'f_dia', 'meter', 'tpoints', 'grade'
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
            "dcno": obj.dcno,
            "colour": obj.colour
        })

    
@csrf_exempt
@require_http_methods(["GET", "POST"])
def RollChecking_ImageUpload(request):

    if request.method == 'GET':

        queryset = RollCheckingImage.objects.select_related('checking_detail').all().order_by('-sl')

        rlno = request.GET.get('rlno')
        dcno = request.GET.get('dcno')
        colour = request.GET.get('colour')

        if rlno:
            queryset = queryset.filter(checking_detail__rlno=rlno)

        if dcno:
            queryset = queryset.filter(checking_detail__colour=dcno)

        if colour:
            queryset = queryset.filter(checking_detail__dcno=colour)

        data = []

        for obj in queryset:
            data.append({
                'sl': obj.sl,
                'checking_detail_id': obj.checking_detail_id,
                'rlno': obj.checking_detail.rlno,
                'colour': obj.checking_detail.colour,
                'dcno': obj.checking_detail.dcno,
                'image': request.build_absolute_uri(obj.image.url)
                if obj.image else None,
            })

        return JsonResponse(data, safe=False)
    
    elif request.method == 'POST':

        rlno = request.POST.get('rlno')
        colour = request.POST.get('colour')
        dcno = request.POST.get('dcno')
        image = request.FILES.get('image')

        if not rlno or not dcno or not colour or not image:
            return JsonResponse(
                {'error': 'rlno, dcno, colour, and image are required'},
                status=400
            )

        try:
            detail = RollCheckingDetails.objects.get(
                rlno=rlno,
                colour=colour,
                dcno=dcno
            )

            obj = RollCheckingImage.objects.create(
                checking_detail=detail,
                image=image
            )

            return JsonResponse({
                'message': 'Image uploaded successfully',
                'sl': obj.sl,
                'checking_detail_id': obj.checking_detail_id,
                'rlno': detail.rlno,
                'colour': detail.colour,
                'dcno': detail.dcno,
                'image': request.build_absolute_uri(obj.image.url)
            }, status=201)

        except Exception as e:
            return JsonResponse(
                {'error': str(e)},
                status=500
            )

@csrf_exempt
def RollChecking_Defect(request):

    if request.method == 'GET':
        rlno = request.GET.get('rlno')
        colour = request.GET.get('colour')
        dcno = request.GET.get('dcno')

        qs = RollCheckingDefect.objects.select_related('checking_detail').all()

        if rlno:
            qs = qs.filter(checking_detail__rlno=rlno)
        if colour:
            qs = qs.filter(checking_detail__colour=colour)
        if dcno:
            qs = qs.filter(checking_detail__dcno=dcno)

        return JsonResponse(
            list(qs.values(
                'sl',
                'checking_detail_id',
                'checking_detail__rlno',
                'checking_detail__colour',
                'checking_detail__dcno',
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
            detail = RollCheckingDetails.objects.get(
                rlno=data['rlno'],
                colour=data.get('colour'),
                dcno=data.get('dcno')
            )

            obj = RollCheckingDefect.objects.create(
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
            obj = RollCheckingDefect.objects.get(sl=sl)
        except RollCheckingDefect.DoesNotExist:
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

        deleted, _ = RollCheckingDefect.objects.filter(sl=sl).delete()

        if not deleted:
            return JsonResponse({'error': 'Record not found'}, status=404)

        return JsonResponse({'message': 'Deleted'})

    return JsonResponse({'error': 'Method not allowed'}, status=405)


def read_body(request):
    if request.content_type and request.content_type.startswith('multipart/form-data'):
        return request.POST

    try:
        return json.loads(request.body or '{}')
    except json.JSONDecodeError:
        return {}


def category_dict(obj):
    return {
        'categoryid': obj.categoryid,
        'category_code': obj.category_code,
        'category_name': obj.category_name,
        'date': obj.date.isoformat() if obj.date else None,
        'log': obj.log,
    }


def defect_dict(request, obj):
    return {
        'defectid': obj.defectid,
        'categoryid': obj.categoryid_id,
        'category_name': obj.categoryid.category_name,
        'defect_code': obj.defect_code,
        'defectname': obj.defectname,
        'defectserial': obj.defectserial,
        'defect_subname': obj.defect_subname,
        'defect_type': obj.defect_type,
        'topbottom': obj.topbottom,
        'tamil': obj.tamil,
        'hindi': obj.hindi,
        'image': (
            request.build_absolute_uri(obj.image)
            if obj.image and obj.image.startswith(('http://', 'https://'))
            else obj.image
        ),
        'date': obj.date.isoformat() if obj.date else None,
        'log': obj.log,
    }

def generate_serials():
    import string

    letters = string.ascii_lowercase

    for first in letters:
        yield first

    for first in letters:
        for second in letters:
            yield first + second


@csrf_exempt
@require_http_methods(['GET', 'POST', 'PUT', 'DELETE'])
def Defect_Category(request):
    if request.method == 'GET':
        queryset = DefectCategory.objects.all().order_by('categoryid')
        categoryid = request.GET.get('categoryid')

        if categoryid:
            queryset = queryset.filter(categoryid=categoryid)

        return JsonResponse(
            [category_dict(obj) for obj in queryset],
            safe=False
        )

    body = read_body(request)
    categoryid = body.get('categoryid') or request.GET.get('categoryid')

    if request.method == 'POST':
        code = body.get('category_code')
        name = body.get('category_name')

        if not code or not name:
            return JsonResponse(
                {'error': 'category_code and category_name are required'},
                status=400
            )

        try:
            obj = DefectCategory.objects.create(
                category_code=code,
                category_name=name,
                log=body.get('log')
            )
        except IntegrityError:
            return JsonResponse(
                {'error': 'Category code already exists'},
                status=409
            )

        return JsonResponse(category_dict(obj), status=201)

    if not categoryid:
        return JsonResponse({'error': 'categoryid is required'}, status=400)

    try:
        obj = DefectCategory.objects.get(categoryid=categoryid)
    except DefectCategory.DoesNotExist:
        return JsonResponse({'error': 'Category not found'}, status=404)

    if request.method == 'PUT':
        for field in ['category_code', 'category_name', 'log']:
            if field in body:
                setattr(obj, field, body[field])

        try:
            obj.save()
        except IntegrityError:
            return JsonResponse(
                {'error': 'Category code already exists'},
                status=409
            )

        return JsonResponse(category_dict(obj))

    try:
        obj.delete()
    except IntegrityError:
        return JsonResponse(
            {'error': 'Cannot delete category while defects reference it'},
            status=409
        )

    return JsonResponse({'message': 'Category deleted successfully'})


@csrf_exempt
@require_http_methods(['GET', 'POST', 'PUT', 'DELETE'])
def Defect_Master(request):
    if request.method == 'GET':
        queryset = DefectMaster.objects.select_related(
            'categoryid'
        ).all().order_by('defectid')

        for param, field in [
            ('defectid', 'defectid'),
            ('categoryid', 'categoryid_id'),
            ('defect_code', 'defect_code'),
        ]:
            value = request.GET.get(param)
            if value:
                queryset = queryset.filter(**{field: value})

        return JsonResponse(
            [defect_dict(request, obj) for obj in queryset],
            safe=False
        )

    body = read_body(request)

    if request.method == 'POST':
        if not body.get('categoryid') or not body.get('defectname'):
            return JsonResponse(
                {'error': 'categoryid and defectname are required'},
                status=400
            )

        try:
            with transaction.atomic():
                category = DefectCategory.objects.get(
                    categoryid=body['categoryid']
                )

                # Empty dropdown = automatically generate next defect code.
                selected_code = (body.get('defect_code') or '').strip()

                if selected_code:
                    # Reuse an existing code belonging to this category.
                    code_exists = DefectMaster.objects.filter(
                        categoryid=category,
                        defect_code=selected_code
                    ).exists()

                    if not code_exists:
                        return JsonResponse(
                            {
                                'error': (
                                    'Selected defect code does not exist '
                                    'in this category'
                                )
                            },
                            status=400
                        )

                    defect_code = selected_code

                else:
                    # Find the highest numeric code for this category.
                    prefix = f'{category.category_code}.'
                    existing_codes = (
                        DefectMaster.objects
                        .filter(categoryid=category)
                        .values_list('defect_code', flat=True)
                        .distinct()
                    )

                    highest_number = 0

                    for code in existing_codes:
                        match = re.fullmatch(
                            re.escape(prefix) + r'(\d+)',
                            code or ''
                        )

                        if match:
                            highest_number = max(
                                highest_number,
                                int(match.group(1))
                            )

                    defect_code = (
                        f'{category.category_code}.{highest_number + 1:02d}'
                    )

                # Find the first unused serial for this code.
                used_serials = set(
                    DefectMaster.objects
                    .filter(defect_code=defect_code)
                    .values_list('defectserial', flat=True)
                )

                defectserial = next(
                    (
                        serial for serial in generate_serials()
                        if serial not in used_serials
                    ),
                    None
                )

                if defectserial is None:
                    return JsonResponse(
                        {'error': 'No available defect serials'},
                        status=400
                    )

                obj = DefectMaster.objects.create(
                    categoryid=category,
                    defect_code=defect_code,
                    defectname=body['defectname'].strip(),
                    defectserial=defectserial,
                    defect_subname=body.get('defect_subname') or None,
                    defect_type=body.get('defect_type') or None,
                    topbottom=body.get('topbottom') or None,
                    tamil=body.get('tamil') or None,
                    hindi=body.get('hindi') or None,
                    log=body.get('log') or None,
                )

        except DefectCategory.DoesNotExist:
            return JsonResponse(
                {'error': 'Category not found'},
                status=404
            )

        except IntegrityError:
            return JsonResponse(
                {
                    'error': (
                        'Defect code and serial already exist. '
                        'Please retry.'
                    )
                },
                status=409
            )

        return JsonResponse(defect_dict(request, obj), status=201)

    if request.method == 'PUT':
        for field in [
            'defect_code', 'defectname', 'defectserial',
            'defect_subname', 'defect_type', 'topbottom',
            'tamil', 'hindi', 'log'
        ]:
            if field in body:
                setattr(obj, field, body[field])

        if 'categoryid' in body:
            try:
                obj.categoryid = DefectCategory.objects.get(
                    categoryid=body['categoryid']
                )
            except DefectCategory.DoesNotExist:
                return JsonResponse({'error': 'Category not found'}, status=404)

        try:
            obj.save()
        except IntegrityError:
            return JsonResponse(
                {'error': 'Defect code and serial already exist'},
                status=409
            )

        return JsonResponse(defect_dict(request, obj))

    obj.delete()
    return JsonResponse({'message': 'Defect deleted successfully'})


@csrf_exempt
@require_POST
def Defect_ImageUpload(request):
    defectid = request.POST.get('defectid')
    image = request.FILES.get('image')

    if not defectid or not image:
        return JsonResponse(
            {'error': 'defectid and image are required'},
            status=400
        )

    try:
        obj = DefectMaster.objects.get(defectid=defectid)
    except DefectMaster.DoesNotExist:
        return JsonResponse({'error': 'Defect not found'}, status=404)

    # Basic image-type validation
    if image.content_type not in ['image/jpeg', 'image/png', 'image/webp']:
        return JsonResponse(
            {'error': 'Only JPEG, PNG, and WEBP images are allowed'},
            status=400
        )

    os.makedirs(settings.DEFECT_IMAGES_ROOT, exist_ok=True)

    filename = f"{uuid.uuid4().hex}_{os.path.basename(image.name)}"
    filepath = os.path.join(settings.DEFECT_IMAGES_ROOT, filename)

    try:
        with open(filepath, 'wb+') as destination:
            for chunk in image.chunks():
                destination.write(chunk)
    except OSError:
        return JsonResponse(
            {'error': 'Unable to save image to server folder'},
            status=500
        )

    obj.image = f"{settings.DEFECT_IMAGES_URL}{filename}"
    obj.save(update_fields=['image'])

    return JsonResponse({
        'message': 'Image uploaded successfully',
        'defectid': obj.defectid,
        'image': obj.image
    })

def save_mistake(data, files, obj=None):

    mist_code = data.get("mist_code", "").strip()
    mist_eng = data.get("mist_eng", "").strip()
    serial = data.get("serial", "").strip()

    # Duplicate checking
    duplicate = MistakeMaster.objects.using("default").filter(
        mist_code__iexact=mist_code,
        mist_eng__iexact=mist_eng
    )

    # Exclude current record during PUT
    if obj:
        duplicate = duplicate.exclude(id=obj.id)

    if duplicate.exists():
        return JsonResponse({
            "status": False,
            "message": "This mistake code and name already exist"
        }, status=400)

    is_update = obj is not None

    if not obj:
        obj = MistakeMaster()

    obj.mist_code = mist_code
    obj.serial = serial
    obj.mist_type = data.get("mist_type")
    obj.mist_eng = mist_eng
    obj.mist_ta = data.get("mist_ta")
    obj.mist_hin = data.get("mist_hin")
    obj.mist_position = data.get("mist_position") or None

    old_image = obj.mist_img.name if obj.pk and obj.mist_img else None

    if "mist_img" in files:
        obj.mist_img = files["mist_img"]

    obj.save(using="default")

    # Delete old image after new image is saved
    if "mist_img" in files and old_image:
        from django.core.files.storage import default_storage
        default_storage.delete(old_image)

    return JsonResponse({
        "status": True,
        "message": "Updated successfully" if is_update else "Created successfully"
    })

@csrf_exempt
def Mistake_Master(request):

    if request.method == "GET":
        mist_type = request.GET.get("mist_type")

        queryset = MistakeMaster.objects.using("default").all()

        if mist_type:
            queryset = queryset.filter(mist_type=mist_type)

        data = list(
            queryset.values(
                "id",
                "mist_code",
                "serial",
                "mist_type",
                "mist_eng",
                "mist_ta",
                "mist_hin",
                "mist_img",
                "mist_position",
            )
        )

        for item in data:
            item["mist_img"] = (
                request.build_absolute_uri("/defect_images/" + item["mist_img"])
                if item["mist_img"] else ""
            )

        return JsonResponse({"status": True, "data": data})

    elif request.method == "POST":

        return save_mistake(
            request.POST,
            request.FILES
        )

    elif request.method == "PUT":

        data, files = MultiPartParser(
            request.META,
            request,
            request.upload_handlers,
            request.encoding
        ).parse()

        try:
            obj = MistakeMaster.objects.using("default").get(
                id=data.get("id")
            )
        except MistakeMaster.DoesNotExist:
            return JsonResponse({
                "status": False,
                "message": "Record not found"
            }, status=404)

        return save_mistake(data, files, obj)

    elif request.method == "DELETE":
        id = json.loads(request.body).get("id")

        MistakeMaster.objects.using("default").filter(id=id).delete()

        return JsonResponse({
            "status": True,
            "message": "Deleted successfully"
        })

    return JsonResponse({"status": False, "message": "Invalid method"})
