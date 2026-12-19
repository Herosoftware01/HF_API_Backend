
import json

from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.db import transaction
from django.shortcuts import get_object_or_404
from datetime import datetime

from .models import Rework, Rework_Defect, ViewUnitCutqtyClr, Rejection, Rejection_Defect


@require_http_methods(["GET", "POST", "PUT", "DELETE"])
def rework_api(request, pk=None):

    # GET - Read + Filters
    if request.method == "GET":

        queryset = Rework.objects.prefetch_related("defects").all()

        # Filters
        jobno = request.GET.get("jobno")
        colour = request.GET.get("colour")
        date = request.GET.get("date")
        from_date = request.GET.get("from_date")
        to_date = request.GET.get("to_date")
        finalchecker = request.GET.get("finalchecker")
        product = request.GET.get("product")
        unit = request.GET.get("unit")

        if jobno:
            queryset = queryset.filter(jobno__icontains=jobno)

        if colour:
            queryset = queryset.filter(colour__icontains=colour)

        if date:
            queryset = queryset.filter(date__date=date)
        elif not pk and not from_date and not to_date:
            queryset = queryset.filter(date__date=datetime.today().date())

        if from_date:
            queryset = queryset.filter(date__date__gte=from_date)

        if to_date:
            queryset = queryset.filter(date__date__lte=to_date)

        if finalchecker:
            queryset = queryset.filter(finalchecker__icontains=finalchecker)

        if product:
            queryset = queryset.filter(product__icontains=product)

        if unit:
            queryset = queryset.filter(unit__icontains=unit)


        # Single record
        if pk:
            queryset = queryset.filter(id=pk)

            if not queryset.exists():
                return JsonResponse({
                    "status": "error",
                    "message": "Rework record not found"
                }, status=404)

        records = queryset.order_by("-id")

        data = [{
            "id": r.id,
            "colour": r.colour,
            "date": r.date,
            "finalchecker": r.finalchecker,
            "jobno": r.jobno,
            "unit": r.unit,
            "totalpcs": r.totalpcs,
            "product": r.product,
            "defects": [
                {
                    "id": d.id,
                    "codeno": d.codeno,
                    "defectserial": d.defectserial,
                    "nospcs": d.nospcs
                }
                for d in r.defects.all()
            ]
        } for r in records]

        return JsonResponse({
            "status": "success",
            "count": len(data),
            "data": data[0] if pk else data
        })

    # POST - Create
    if request.method == "POST":
        try:
            data = json.loads(request.body)

            with transaction.atomic():

                record_date = datetime.fromisoformat(data.get("date"))
                # Duplicate check
                duplicate = Rework.objects.filter(
                    jobno=data.get("jobno"),
                    colour=data.get("colour"),
                    product=data.get("product"),
                    date__date=record_date.date()
                ).exists()

                if duplicate:
                    return JsonResponse({
                        "status": "error",
                        "message": "This rework record already exists for today."
                    }, status=400)

                record = Rework.objects.create(
                    colour=data.get("colour"),
                    date=record_date,
                    finalchecker=data.get("finalchecker"),
                    jobno=data.get("jobno"),
                    totalpcs=data.get("totalpcs"),
                    unit=data.get("unit"),
                    product=data.get("product"),
                )

                for d in data.get("defects", []):
                    Rework_Defect.objects.create(
                        checking=record,
                        codeno=d.get("codeno"),
                        defectserial=d.get("defectserial"),
                        nospcs=d.get("nospcs")
                    )

            return JsonResponse({
                "status": "success",
                "message": "Rework created successfully",
                "id": record.id
            }, status=201)

        except (ValueError, TypeError) as e:
            return JsonResponse({
                "status": "error",
                "message": str(e)
            }, status=400)

    # PUT - Update
    if request.method == "PUT":
        try:
            data = json.loads(request.body)

            with transaction.atomic():

                record = get_object_or_404(Rework, id=pk)

                fields = [
                    "colour", "date", "finalchecker", "jobno",
                    "unit", "totalpcs", "product"
                ]

                for field in fields:
                    if field in data:
                        setattr(record, field, data[field])

                record.save()

                if "defects" in data:
                    record.defects.all().delete()

                    for d in data["defects"]:
                        Rework_Defect.objects.create(
                            checking=record,
                            codeno=d.get("codeno"),
                            defectserial=d.get("defectserial"),
                            nospcs=d.get("nospcs")
                        )

            return JsonResponse({
                "status": "success",
                "message": "Rework updated successfully"
            })

        except (ValueError, TypeError) as e:
            return JsonResponse({
                "status": "error",
                "message": str(e)
            }, status=400)

    # DELETE
    if request.method == "DELETE":
        with transaction.atomic():
            record = get_object_or_404(Rework, id=pk)

            record.defects.all().delete()
            record.delete()

        return JsonResponse({
            "status": "success",
            "message": "Rework deleted successfully"
        })


def rework_list(request):
    try:
        jobno = request.GET.get('jobno', '').strip()
        colour = request.GET.get('colour', '').strip()
        unit = request.GET.get('unit', '').strip()
        from_date = request.GET.get("from_date")
        to_date = request.GET.get("to_date")
        product = request.GET.get("product", '').strip()

        queryset = Rework.objects.prefetch_related('defects').all()

        if jobno:
            queryset = queryset.filter(jobno__icontains=jobno)

        if colour:
            queryset = queryset.filter(colour__icontains=colour)

        if unit:
            queryset = queryset.filter(unit__icontains=unit)

        if from_date:
            queryset = queryset.filter(date__date__gte=from_date)

        if to_date:
            queryset = queryset.filter(date__date__lte=to_date)

        if product:
            queryset = queryset.filter(product__icontains=product)

        queryset = queryset.order_by('-id')

        data = []

        for item in queryset:
            defects = [
                {
                    "codeno": defect.codeno,
                    "defectserial": defect.defectserial,
                    "nospcs": defect.nospcs,
                }
                for defect in item.defects.all()
            ]

            data.append({
                "id": item.id,
                "jobno": item.jobno,
                "product": item.product,
                "colour": item.colour,
                "finalchecker": item.finalchecker,
                "totalpcs": item.totalpcs,
                "unit": item.unit,
                "date": item.date.strftime("%d/%m/%Y %I:%M %p") if item.date else None,
                "created_at": item.created_at.strftime("%d/%m/%Y %I:%M %p"),
                "defects": defects,
            })

        return JsonResponse({
            "status": "success",
            "data": data
        })

    except Exception as e:
        return JsonResponse({
            "status": "error",
            "message": str(e)
        }, status=500)

def cutting_details(request):
    try:
        jobno = request.GET.get('jobno', '').strip()
        colour = request.GET.get('colour', '').strip()
        unit = request.GET.get('unit', '').strip()
        myr = request.GET.get('myr', '').strip()

        queryset = ViewUnitCutqtyClr.objects.using('demo').all()

        if jobno:
            queryset = queryset.filter(jobno__icontains=jobno)

        if colour:
            queryset = queryset.filter(colour__icontains=colour)

        if unit:
            queryset = queryset.filter(unit__icontains=unit)

        if myr:
            queryset = queryset.filter(myr__icontains=myr)

        data = list(queryset.values('myr', 'jobno', 'unit', 'topbottom', 'colour', 'pc'))

        return JsonResponse({
            "status": "success",
            "data": data
        })

    except Exception as e:
        return JsonResponse({
            "status": "error",
            "message": str(e)
        }, status=500)

@require_http_methods(["GET", "POST", "PUT", "DELETE"])
def rejection_api(request, pk=None):

    # GET - Read + Filters
    if request.method == "GET":

        queryset = Rejection.objects.prefetch_related("rejections").all()

        # Filters
        jobno = request.GET.get("jobno")
        colour = request.GET.get("colour")
        date = request.GET.get("date")
        from_date = request.GET.get("from_date")
        to_date = request.GET.get("to_date")
        finalchecker = request.GET.get("finalchecker")
        product = request.GET.get("product")
        unit = request.GET.get("unit")

        if jobno:
            queryset = queryset.filter(jobno__icontains=jobno)

        if colour:
            queryset = queryset.filter(colour__icontains=colour)

        if date:
            queryset = queryset.filter(date__date=date)
        elif not pk and not from_date and not to_date:
            queryset = queryset.filter(date__date=datetime.today().date())

        if from_date:
            queryset = queryset.filter(date__date__gte=from_date)

        if to_date:
            queryset = queryset.filter(date__date__lte=to_date)

        if finalchecker:
            queryset = queryset.filter(finalchecker__icontains=finalchecker)

        if product:
            queryset = queryset.filter(product__icontains=product)

        if unit:
            queryset = queryset.filter(unit__icontains=unit)


        # Single record
        if pk:
            queryset = queryset.filter(id=pk)

            if not queryset.exists():
                return JsonResponse({
                    "status": "error",
                    "message": "Rework record not found"
                }, status=404)

        records = queryset.order_by("-id")

        data = [{
            "id": r.id,
            "colour": r.colour,
            "date": r.date,
            "finalchecker": r.finalchecker,
            "jobno": r.jobno,
            "unit": r.unit,
            "totalpcs": r.totalpcs,
            "product": r.product,
            "defects": [
                {
                    "id": d.id,
                    "codeno": d.codeno,
                    "defectserial": d.defectserial,
                    "nospcs": d.nospcs
                }
                for d in r.rejections.all()
            ]
        } for r in records]

        return JsonResponse({
            "status": "success",
            "count": len(data),
            "data": data[0] if pk else data
        })

    # POST - Create
    if request.method == "POST":
        try:
            data = json.loads(request.body)

            with transaction.atomic():

                record_date = datetime.fromisoformat(data.get("date"))
                # Duplicate check
                duplicate = Rejection.objects.filter(
                    jobno=data.get("jobno"),
                    colour=data.get("colour"),
                    product=data.get("product"),
                    date__date=record_date.date()
                ).exists()

                if duplicate:
                    return JsonResponse({
                        "status": "error",
                        "message": "This rework record already exists for today."
                    }, status=400)

                record = Rejection.objects.create(
                    colour=data.get("colour"),
                    date=record_date,
                    finalchecker=data.get("finalchecker"),
                    jobno=data.get("jobno"),
                    totalpcs=data.get("totalpcs"),
                    unit=data.get("unit"),
                    product=data.get("product"),
                )

                for d in data.get("rejections", []):
                    Rejection_Defect.objects.create(
                        checking=record,
                        codeno=d.get("codeno"),
                        defectserial=d.get("defectserial"),
                        nospcs=d.get("nospcs")
                    )

            return JsonResponse({
                "status": "success",
                "message": "Rework created successfully",
                "id": record.id
            }, status=201)

        except (ValueError, TypeError) as e:
            return JsonResponse({
                "status": "error",
                "message": str(e)
            }, status=400)

    # PUT - Update
    if request.method == "PUT":
        try:
            data = json.loads(request.body)

            with transaction.atomic():

                record = get_object_or_404(Rejection, id=pk)

                fields = [
                    "colour", "date", "finalchecker", "jobno",
                    "unit", "totalpcs", "product"
                ]

                for field in fields:
                    if field in data:
                        setattr(record, field, data[field])

                record.save()

                if "rejections" in data:
                    record.rejections.all().delete()

                    for d in data["rejections"]:
                        Rejection_Defect.objects.create(
                            checking=record,
                            codeno=d.get("codeno"),
                            defectserial=d.get("defectserial"),
                            nospcs=d.get("nospcs")
                        )

            return JsonResponse({
                "status": "success",
                "message": "Rework updated successfully"
            })

        except (ValueError, TypeError) as e:
            return JsonResponse({
                "status": "error",
                "message": str(e)
            }, status=400)

    # DELETE
    if request.method == "DELETE":
        with transaction.atomic():
            record = get_object_or_404(Rejection, id=pk)

            record.rejections.all().delete()
            record.delete()

        return JsonResponse({
            "status": "success",
            "message": "Rework deleted successfully"
        })


def rejection_list(request):
    try:
        jobno = request.GET.get('jobno', '').strip()
        colour = request.GET.get('colour', '').strip()
        unit = request.GET.get('unit', '').strip()
        from_date = request.GET.get("from_date")
        to_date = request.GET.get("to_date")
        product = request.GET.get("product", '').strip()

        queryset = Rejection.objects.prefetch_related('rejections').all()

        if jobno:
            queryset = queryset.filter(jobno__icontains=jobno)

        if colour:
            queryset = queryset.filter(colour__icontains=colour)

        if unit:
            queryset = queryset.filter(unit__icontains=unit)

        if from_date:
            queryset = queryset.filter(date__date__gte=from_date)

        if to_date:
            queryset = queryset.filter(date__date__lte=to_date)

        if product:
            queryset = queryset.filter(product__icontains=product)

        queryset = queryset.order_by('-id')

        data = []

        for item in queryset:
            defects = [
                {
                    "codeno": defect.codeno,
                    "defectserial": defect.defectserial,
                    "nospcs": defect.nospcs,
                }
                for defect in item.rejections.all()
            ]

            data.append({
                "id": item.id,
                "jobno": item.jobno,
                "product": item.product,
                "colour": item.colour,
                "finalchecker": item.finalchecker,
                "totalpcs": item.totalpcs,
                "unit": item.unit,
                "date": item.date.strftime("%d/%m/%Y %I:%M %p") if item.date else None,
                "created_at": item.created_at.strftime("%d/%m/%Y %I:%M %p"),
                "defects": defects,
            })

        return JsonResponse({
            "status": "success",
            "data": data
        })

    except Exception as e:
        return JsonResponse({
            "status": "error",
            "message": str(e)
        }, status=500)