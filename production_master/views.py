import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .serializers import StyleSerializer, TopBottomSerializer
from .models import Mas_TopBottom,MasCat,MasStyle,MasCategory,ProcessMaster,ProcessMasterdata,Out_Supplier
from django.core.exceptions import ValidationError
from django.core.validators import validate_email



@csrf_exempt
@require_http_methods(["GET", "POST"])
def topbottom_list(request):

    if request.method == "GET":
        records = Mas_TopBottom.objects.all().order_by('-topbottom_id')

        data = list(records.values(
            'topbottom_id',
            'topbottom_des',
            'act',
            'sl',
            'ty',
            'created_at'
        ))

        for item in data:
            item['created_at'] = item['created_at'].isoformat()

        return JsonResponse(data, safe=False)

    if request.method == "POST":
        body = json.loads(request.body)

        obj = Mas_TopBottom.objects.create(
            topbottom_des=body['topbottom_des'],
            act=body['act'],
            sl=body.get('sl') or None,
            ty=body['ty'],
            created_at=timezone.now()
        )

        return JsonResponse({
            "message": "Created Successfully",
            "topbottom_id": obj.topbottom_id
        }, status=201)


@csrf_exempt
@require_http_methods(["GET", "PUT", "DELETE"])
def topbottom_detail(request, pk):

    try:
        obj = Mas_TopBottom.objects.get(topbottom_id=pk)
    except Mas_TopBottom.DoesNotExist:
        return JsonResponse({"message": "Not Found"}, status=404)

    if request.method == "GET":
        return JsonResponse({
            "topbottom_id": obj.topbottom_id,
            "topbottom_des": obj.topbottom_des,
            "act": obj.act,
            "sl": obj.sl,
            "ty": obj.ty,
            "created_at": obj.created_at.isoformat()
        })

    elif request.method == "PUT":
        body = json.loads(request.body)

        obj.topbottom_des = body['topbottom_des']
        obj.act = body['act']
        obj.sl = body.get('sl') or None
        obj.ty = body['ty']

        obj.save()

        return JsonResponse({"message": "Updated Successfully"})

    elif request.method == "DELETE":
        obj.delete()

        return JsonResponse({"message": "Deleted Successfully"})


@csrf_exempt
@require_http_methods(["GET", "POST"])
def cat_list(request):

    # GET ALL
    if request.method == "GET":

        records = MasCat.objects.all().order_by('-catid')

        data = list(records.values(
            'catid',
            'category',
            'active'
        ))

        return JsonResponse(data, safe=False)

    # CREATE
    elif request.method == "POST":

        body = json.loads(request.body)

        obj = MasCat.objects.create(
            category=body['category'],
            active=body.get('active', 'Y')
        )

        return JsonResponse({
            "message": "Created Successfully",
            "catid": obj.catid
        }, status=201)


@csrf_exempt
@require_http_methods(["GET", "PUT", "DELETE"])
def cat_detail(request, pk):

    try:
        obj = MasCat.objects.get(catid=pk)

    except MasCat.DoesNotExist:
        return JsonResponse({
            "message": "Record Not Found"
        }, status=404)

    # GET SINGLE
    if request.method == "GET":

        return JsonResponse({
            "catid": obj.catid,
            "category": obj.category,
            "active": obj.active
        })

    # UPDATE
    elif request.method == "PUT":

        body = json.loads(request.body)

        obj.category = body['category']
        obj.active = body['active']

        obj.save()

        return JsonResponse({
            "message": "Updated Successfully"
        })

    # DELETE
    elif request.method == "DELETE":

        obj.delete()

        return JsonResponse({
            "message": "Deleted Successfully"
        })


# ---------------------------------------------------------------------------
# OUT SUPPLIER
# ---------------------------------------------------------------------------

def _out_supplier_dict(obj):
    return {
        "id": obj.id,
        "supplier_name": obj.supplier_name,
        "supplier_address": obj.supplier_address,
        "supplier_contact": obj.supplier_contact,
        "supplier_email": obj.supplier_email,
        "created_at": obj.created_at.isoformat() if obj.created_at else None,
    }


def _validate_out_supplier(request, exclude_id=None):
    """Return (cleaned_data, error_message). Exactly one of them is None."""
    try:
        body = json.loads(request.body or b"{}")
    except (ValueError, TypeError):
        return None, "Invalid request body"
    if not isinstance(body, dict):
        return None, "Invalid request body"

    def text(key):
        value = body.get(key)
        return str(value).strip() if value is not None else ""

    name = text("supplier_name")
    address = text("supplier_address")
    contact = text("supplier_contact")
    email = text("supplier_email")

    if not name:
        return None, "Supplier name is required"
    if len(name) > 100:
        return None, "Supplier name must be 100 characters or fewer"
    if not address:
        return None, "Supplier address is required"
    if len(contact) > 100:
        return None, "Contact must be 100 characters or fewer"
    if email:
        if len(email) > 254:
            return None, "Enter a valid email address"
        try:
            validate_email(email)
        except ValidationError:
            return None, "Enter a valid email address"

    duplicates = Out_Supplier.objects.filter(supplier_name__iexact=name)
    if exclude_id is not None:
        duplicates = duplicates.exclude(id=exclude_id)
    if duplicates.exists():
        return None, "Supplier already exists"

    return {
        "supplier_name": name,
        "supplier_address": address,
        "supplier_contact": contact or None,
        "supplier_email": email or None,
    }, None


@csrf_exempt
@require_http_methods(["GET", "POST"])
def out_supplier_list(request):

    if request.method == "GET":
        records = Out_Supplier.objects.all().order_by('-created_at', '-id')
        return JsonResponse([_out_supplier_dict(obj) for obj in records], safe=False)

    data, error = _validate_out_supplier(request)
    if error:
        return JsonResponse({"message": error}, status=400)

    obj = Out_Supplier.objects.create(**data)

    return JsonResponse({
        "message": "Created Successfully",
        "id": obj.id
    }, status=201)


@csrf_exempt
@require_http_methods(["GET", "PUT", "DELETE"])
def out_supplier_detail(request, pk):

    try:
        obj = Out_Supplier.objects.get(id=pk)
    except Out_Supplier.DoesNotExist:
        return JsonResponse({"message": "Supplier not found"}, status=404)

    if request.method == "GET":
        return JsonResponse(_out_supplier_dict(obj))

    if request.method == "PUT":
        data, error = _validate_out_supplier(request, exclude_id=obj.id)
        if error:
            return JsonResponse({"message": error}, status=400)

        for field, value in data.items():
            setattr(obj, field, value)
        obj.save()

        return JsonResponse({"message": "Updated Successfully"})

    obj.delete()

    return JsonResponse({"message": "Deleted Successfully"})



# GET - Dropdown data
@api_view(['GET'])
def style_topbottom_list(request):
    data = Mas_TopBottom.objects.filter(act='Y').order_by(
        'topbottom_des'
    )
    serializer = TopBottomSerializer(data, many=True)
    return Response(serializer.data)


# CRUD - Style Master
@api_view(['GET', 'POST'])
def style_list(request):

    if request.method == 'GET':
        data = MasStyle.objects.all().order_by('-styleid')
        serializer = StyleSerializer(data, many=True)
        return Response(serializer.data)

    if request.method == 'POST':
        serializer = StyleSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'DELETE'])
def style_detail(request, pk):

    try:
        style = MasStyle.objects.get(styleid=pk)
    except MasStyle.DoesNotExist:
        return Response(
            {'error': 'Style not found'},
            status=status.HTTP_404_NOT_FOUND
        )

    if request.method == 'GET':
        serializer = StyleSerializer(style)
        return Response(serializer.data)

    elif request.method == 'PUT':
        serializer = StyleSerializer(
            style, data=request.data
        )

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'DELETE':
        style.delete()
        return Response(
            {'message': 'Style deleted successfully'},
            status=status.HTTP_200_OK
        )


# GET - Production Category dropdown (Mas_Category in "main" database)
@api_view(['GET'])
def production_category_list(request):
    data = list(
        MasCategory.objects.using("main")
        .exclude(category__isnull=True)
        .exclude(category="")
        .order_by('category')
        .values('cat_id', 'category', 'act')
    )
    return Response(data)



PROCESS_MASTER_FIELDS = (
    'id', 'processname', 'processtype', 'machine_type', 'thread', 'partname',
    'style', 'category', 'normal', 'yd', 'sf', 'created_at',
)
PROCESS_LINE_FIELDS = ('id', 'process_description', 'n_sam', 'n_cm', 'yd_sam', 'yd_cm', 'sf_sam', 'sf_cm')


# GET  - list of saved processes (for the "Open" popup)
# POST - save (see process_save)
@api_view(['GET', 'POST'])
def process_list(request):
    if request.method == 'POST':
        return process_save(request)

    from django.db.models import Count
    data = list(
        ProcessMaster.objects
        .annotate(line_count=Count('processmasterdata'))
        .order_by('-id')
        .values(*PROCESS_MASTER_FIELDS, 'line_count')
    )
    return Response(data)


# GET - one process with its lines (to load into the page for editing)
@api_view(['GET'])
def process_detail(request, pk):
    master = ProcessMaster.objects.filter(id=pk).values(*PROCESS_MASTER_FIELDS).first()
    if not master:
        return Response({'error': 'Process not found'}, status=status.HTTP_404_NOT_FOUND)
    master['lines'] = list(
        ProcessMasterdata.objects.filter(master_id_id=pk).order_by('id').values(*PROCESS_LINE_FIELDS)
    )
    return Response(master)


# SAVE - Process Master (header -> Process_Master, lines -> Process_Masterdata)
# "id" given (opened for edit) -> that record is updated; otherwise same process name -> updated;
# else a new record is created. Lines of an updated record are replaced.
def process_save(request):
    from decimal import Decimal, InvalidOperation
    from django.db import transaction

    body = request.data

    def text(key):
        return str(body.get(key) or '').strip()

    def dec(v):
        try:
            return None if v in (None, '') else Decimal(str(v)).quantize(Decimal('0.01'))
        except InvalidOperation:
            return None

    def num(v):
        try:
            return None if v in (None, '') else int(round(float(v)))
        except (TypeError, ValueError):
            return None

    header = {
        'processname': text('processname'),
        'processtype': text('processtype'),
        'machine_type': text('machine_type'),
        'thread': text('thread'),
        'partname': text('partname'),
        'style': text('style'),
        'category': text('category'),
    }

    missing = [k for k, v in header.items() if not v]
    if missing:
        return Response({'error': f"Required: {', '.join(missing)}"}, status=status.HTTP_400_BAD_REQUEST)
    too_long = [k for k, v in header.items() if len(v) > 100]
    if too_long:
        return Response({'error': f"Max 100 characters: {', '.join(too_long)}"}, status=status.HTTP_400_BAD_REQUEST)

    yd = bool(body.get('yd'))
    sf = bool(body.get('sf'))

    lines = body.get('lines') or []
    if not lines:
        return Response({'error': 'No process lines to save'}, status=status.HTTP_400_BAD_REQUEST)
    for ln in lines:
        d = str(ln.get('process_description') or '').strip()
        if not d or len(d) > 100:
            return Response({'error': f"Invalid process description (max 100 characters): {d}"},
                            status=status.HTTP_400_BAD_REQUEST)

    with transaction.atomic():
        edit_id = body.get('id')
        if edit_id:
            master = ProcessMaster.objects.filter(id=edit_id).first()
            if master is None:
                return Response({'error': 'Process to update was not found'}, status=status.HTTP_404_NOT_FOUND)
        else:
            master = ProcessMaster.objects.filter(processname=header['processname']).first()
        # another record already uses this process name
        if ProcessMaster.objects.filter(processname=header['processname']).exclude(id=getattr(master, 'id', None)).exists():
            return Response({'error': 'Process name already exists'}, status=status.HTTP_400_BAD_REQUEST)
        created = master is None
        if created:
            master = ProcessMaster(created_at=timezone.now())
        for k, v in header.items():
            setattr(master, k, v)
        master.normal = True
        master.yd = yd
        master.sf = sf
        master.save()

        ProcessMasterdata.objects.filter(master_id=master).delete()
        ProcessMasterdata.objects.bulk_create([
            ProcessMasterdata(
                master_id=master,
                process_description=str(ln.get('process_description')).strip(),
                n_sam=dec(ln.get('n_sam')),
                n_cm=num(ln.get('n_cm')),
                yd_sam=dec(ln.get('yd_sam')) if yd else None,
                yd_cm=num(ln.get('yd_cm')) if yd else None,
                sf_sam=dec(ln.get('sf_sam')) if sf else None,
                sf_cm=num(ln.get('sf_cm')) if sf else None,
            )
            for ln in lines
        ])

    data = list(ProcessMasterdata.objects.filter(master_id=master).order_by('id').values(*PROCESS_LINE_FIELDS))
    return Response({
        'message': 'Created Successfully' if created else 'Updated Successfully',
        'id': master.id,
        'lines': data,
    }, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)
