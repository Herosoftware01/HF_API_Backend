import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .serializers import StyleSerializer, TopBottomSerializer
from .models import Mas_TopBottom,MasCat,MasStyle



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
