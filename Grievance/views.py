import json
from django.http import JsonResponse
from django.db.models import F
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.db import transaction
from .models import CategoryMaster, SubCategoryMaster, Details, Transfer, Investigation, Solution, Hrworkdetails, next_grievance_id


@require_http_methods(["GET", "POST"])
def Category_API(request):

    if request.method == "GET":
        data = list(CategoryMaster.objects.all().values())
        return JsonResponse({"data": data})

    data = json.loads(request.body)

    category = CategoryMaster.objects.create(
        category_name=data.get("category_name"),
        active=data.get("active", True)
    )

    return JsonResponse({"message": "Category saved", "id": category.category_id})


@require_http_methods(["PUT", "DELETE"])
def Category_Detail_API(request, pk):

    category = CategoryMaster.objects.get(category_id=pk)

    if request.method == "DELETE":
        category.delete()
        return JsonResponse({"message": "Category deleted"})

    data = json.loads(request.body)

    category.category_name = data.get("category_name", category.category_name)
    category.active = data.get("active", category.active)
    category.save()

    return JsonResponse({"message": "Category updated"})


@require_http_methods(["GET", "POST"])
def SubCategory_API(request):

    if request.method == "GET":
        data = list(
            SubCategoryMaster.objects.select_related("category").values(
                "subcategory_id",
                "subcategory_name",
                "active",
                "role",
                "category_id",
                category_name=F("category__category_name")
            )
        )
        return JsonResponse({"data": data})

    data = json.loads(request.body)

    sub = SubCategoryMaster.objects.create(
        category_id=data.get("category_id"),
        subcategory_name=data.get("subcategory_name"),
        role=data.get("role"),
        active=data.get("active", True)
    )

    return JsonResponse({"message": "Subcategory saved", "id": sub.subcategory_id})


@require_http_methods(["PUT", "DELETE"])
def SubCategory_Detail_API(request, pk):

    sub = SubCategoryMaster.objects.get(subcategory_id=pk)

    if request.method == "DELETE":
        sub.delete()
        return JsonResponse({"message": "Subcategory deleted"})

    data = json.loads(request.body)

    sub.category_id = data.get("category_id", sub.category_id)
    sub.subcategory_name = data.get("subcategory_name", sub.subcategory_name)
    sub.role = data.get("role", sub.role)
    sub.active = data.get("active", sub.active)
    sub.save()

    return JsonResponse({"message": "Subcategory updated"})


@csrf_exempt
@require_http_methods(["GET", "POST", "PUT", "DELETE"])
def grievance_api(request, grievance_id=None):

    if request.method == "GET":
        qs = Details.objects.select_related("subcategory")
        emp_code = request.GET.get("emp_code")

        if grievance_id:
            qs = qs.filter(grievance_id=grievance_id)

        if emp_code:
            qs = qs.filter(emp_code=emp_code)

        data = [{
            "slno": x.slno,
            "grievance_id": x.grievance_id,
            "subcategory": x.subcategory_id,
            "role": x.role,
            "description": x.description,
            "voice_note": x.voice_note.url if x.voice_note else None,
            "Attachment": x.Attachment.url if x.Attachment else None,
            "anonymous": x.anonymous,
            "emp_code": "Anonymous Employee" if x.anonymous else x.emp_code,
            "status": x.status,
            "date": x.date.strftime("%d-%m-%Y %I:%M %p")
        } for x in qs.order_by("-date")]

        return JsonResponse({"status": True, "data": data})

    elif request.method == "POST":
        try:
            data = request.POST
            anonymous = data.get("anonymous", "false").lower() == "true"

            with transaction.atomic():
                record = Details.objects.create(
                    grievance_id=next_grievance_id(),
                    subcategory_id=data.get("subcategory"),
                    role=data.get("role"),
                    description=data.get("description"),
                    voice_note=request.FILES.get("voice_note"),
                    Attachment=request.FILES.get("Attachment"),
                    anonymous=anonymous,
                    emp_code=data.get("emp_code")
                )

            return JsonResponse({
                "status": True,
                "message": "Grievance created successfully",
                "grievance_id": record.grievance_id
            })

        except Exception as e:
            return JsonResponse({"status": False, "message": str(e)}, status=400)

    elif request.method == "PUT":
        try:
            record = Details.objects.get(grievance_id=grievance_id)

            data = request.POST if request.content_type.startswith(
                "multipart/form-data"
            ) else json.loads(request.body or "{}")

            for field in ["role", "description", "status"]:
                if field in data:
                    setattr(record, field, data[field])

            if "subcategory" in data:
                record.subcategory_id = data["subcategory"]

            if "anonymous" in data:
                record.anonymous = str(data["anonymous"]).lower() == "true"

            record.emp_code = data.get("emp_code") or record.emp_code
            if record.emp_code == "Anonymous Employee":
                record.emp_code = Details.objects.get(pk=record.pk).emp_code

            if "voice_note" in request.FILES:
                record.voice_note = request.FILES["voice_note"]

            if "Attachment" in request.FILES:
                record.Attachment = request.FILES["Attachment"]

            record.save()

            return JsonResponse({
                "status": True,
                "message": "Grievance updated successfully"
            })

        except Details.DoesNotExist:
            return JsonResponse({"status": False, "message": "Grievance not found"}, status=404)

        except Exception as e:
            return JsonResponse({"status": False, "message": str(e)}, status=400)

    elif request.method == "DELETE":
        try:
            Details.objects.get(grievance_id=grievance_id).delete()

            return JsonResponse({
                "status": True,
                "message": "Grievance deleted successfully"
            })

        except Details.DoesNotExist:
            return JsonResponse({"status": False, "message": "Grievance not found"}, status=404)

def EmpStaff_Api(request):

    if request.method == "GET":
        code = request.GET.get("code")
        queryset = Hrworkdetails.objects.all()

        if code:
            queryset = queryset.filter(code=code)

        data = list(queryset.values())
        return JsonResponse(data, safe=False)
