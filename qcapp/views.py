from itertools import count

from django.shortcuts import render,get_object_or_404
from django.db import connections
from rest_framework.decorators import api_view
from django.db.models import Exists, OuterRef
from django.utils.dateparse import parse_date, parse_datetime
# import pandas as pd
from rest_framework.views import APIView
from zoneinfo import ZoneInfo
from rest_framework.response import Response
from rest_framework import status, permissions
from .models import QcAdminMistake,MeasurementMas,defect_code, defect_list,MasContract,ViewPlandetailsWithratio,ViewCuttingMeasurmentpending,MmstAssign,MeasurementData,MeasurementEntry,cut_sample_data_final,Cont_employee,sequency_data,cut_sample_data,cut_sample_data_final,VueUser,Unit,Needle_change,Line,roving_qc_mistake,qc_piece_final, MachineAllocation, machine_details, emp_allocate, emp_online_offline_data, Empwisesal, VueProcessSequence,qc_hourly_approval,VueUloginRole,QcHourlyApproval 
from .serializers import QcAdminMistakeSerializer,UnitSerializer,MachineTrasnsferSerializer,MachineSerializer,LineSerializer, MachineAllocationSerializer, VueProcessSequenceSerializer
from collections import defaultdict
from django.utils.timezone import now
from django.conf import settings
from django.http import JsonResponse
from django.core.files.base import ContentFile
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET
import json
import base64
from decimal import Decimal, InvalidOperation
from django.utils.dateparse import parse_date
from datetime import date, datetime, timedelta
from django.db.models import Sum, Max
from datetime import time
from django.utils import timezone
from django.db.models import Case, When, Value, IntegerField,Sum
from django.utils.timezone import localtime
from production_live_scan.models import Assembly_data, dependency, user_unit_permission
from datetime import time as time_cls, datetime as datetime_cls, timedelta
from collections import defaultdict
from herofashion.models import User
from datetime import date
from django.db.models import Q
from django.db import transaction, IntegrityError
from django.db.models import Max


from django.contrib.auth import get_user_model
User = get_user_model()
from production_live_scan.models import Assembly_data, dependency,dependency_data, user_unit_permission
from bundle_tracking.models import TrsMcutstickerprod, MasTopbottom, Msizes
from advance.models import HrWrkdtlsnew




class QcAdminMistakeAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    # def get(self, request):
    #     mistakes = QcAdminMistake.objects.all()
    #     serializer = QcAdminMistakeSerializer(mistakes, many=True)
    #     return Response(serializer.data)

    def get(self, request):
        priority_order = Case(
            When(name="Needle Holes", then=Value(1)),
            When(name="Skip Stitch", then=Value(2)),
            When(name="Loose Stitch", then=Value(3)),
            When(name="Broken Stitch", then=Value(4)),
            default=Value(5),
            output_field=IntegerField(),
        )

        mistakes = QcAdminMistake.objects.annotate(
            priority=priority_order
        ).order_by('priority', 'id')

        serializer = QcAdminMistakeSerializer(mistakes, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = QcAdminMistakeSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class QcAdminMistakeDetailAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self, pk):
        try:
            return QcAdminMistake.objects.get(pk=pk)
        except QcAdminMistake.DoesNotExist:
            return None

    def get(self, request, pk):
        mistake = self.get_object(pk)
        if not mistake:
            return Response({"error": "Not found"}, status=404)

        serializer = QcAdminMistakeSerializer(mistake)
        return Response(serializer.data)

    def put(self, request, pk):
        mistake = self.get_object(pk)
        if not mistake:
            return Response({"error": "Not found"}, status=404)

        serializer = QcAdminMistakeSerializer(mistake, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

        return Response(serializer.errors, status=400)

    def patch(self, request, pk):
        mistake = self.get_object(pk)
        if not mistake:
            return Response({"error": "Not found"}, status=404)

        serializer = QcAdminMistakeSerializer(
            mistake, data=request.data, partial=True
        )

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)

        return Response(serializer.errors, status=400)

    def delete(self, request, pk):
        mistake = self.get_object(pk)
        if not mistake:
            return Response({"error": "Not found"}, status=404)

        mistake.delete()
        return Response(status=204) 




class LineAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):

        lines = Line.objects.all()

        grouped_data = defaultdict(list)

        for line in lines:
            grouped_data[line.unit_id].append(line.line_number)

        response_data = []

        for unit, line_numbers in grouped_data.items():
            response_data.append({
                "unit": unit,
                "lines": line_numbers
            })

        return Response(response_data)


    # CREATE LINE
    def post(self, request):

        serializer = LineSerializer(data=request.data)

        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


    # DELETE LINE
    def delete(self, request, pk):

        try:
            line = Line.objects.get(pk=pk)
            line.delete()
            return Response({"message":"Line deleted"},status=status.HTTP_204_NO_CONTENT)

        except Line.DoesNotExist:
            return Response({"error":"Line not found"},status=status.HTTP_404_NOT_FOUND)
        



@api_view(['GET'])
def get_bundle_data(request):
    try:
        bundle_id = request.GET.get('bundle_id')
       
        if not bundle_id:
            return Response({"error": "bundle_id is required"}, status=400)

        with connections['demo'].cursor() as cursor:
            cursor.execute(
                "EXEC dbo.GetOrderBundleList_ByBundID @BundID=%s",
                [bundle_id]
            )

            if cursor.description is None:
                return Response({"message": "Bundle Not Found"}, status=404)

            columns = [col[0] for col in cursor.description]
            results = [
                dict(zip(columns, row))
                for row in cursor.fetchall()
            ]

        if not results:
            return Response({"message": "Bundle Not Found"}, status=404)

     
        bundle_ids_from_api = [
            str(item.get('bundid')) for item in results if item.get('bundid') is not None
        ]

        checked_bundle_ids = set(
            qc_piece_final.objects.filter(
                bundle_id__in=bundle_ids_from_api
            ).exclude(qc_type='rowing_qc')   #  ignore rowing_qc
            .values_list('bundle_id', flat=True)
        )

        for item in results:
            bund_id = str(item.get('bundid'))

            if bund_id in checked_bundle_ids:
                return Response({
                    "message": "This bundle is already checked"
                }, status=200)

        return Response(results)

    except Exception as e:
        return Response(
            {"error": "Something went wrong", "details": str(e)},
            status=500
        )

from .models import qc_piece_data


@api_view(['POST'])
def save_piece(request):
    data = request.data
    user_id = data.get("userId")

    if not user_id:
        return Response({"status": "error", "message": "user_id is required"}, status=400)
    
    bundle_no = data.get("bundle_no")
    bundle_id = data.get("bundle_id")
    jobno = data.get("jobno")
    product = data.get("product")
    color = data.get("color")
    size = data.get("size")
    # unit = data.get("unit")
    unit = int(data.get("unit"))
    line = int(data.get("line"))
    seq = data.get("seq")
    machine_id = data.get("machineId")
    qc_type = data.get("qc_type")
    total_pieces = int(data.get("total_pieces") or 0)
    piece_no = int(data.get("piece_no") or 0)
    total_mistake = int(data.get("total_mistake") or 0)
    mistake_percentage = data.get("mistake_percentage")
    defects = data.get("defects", [])
    # emp_id = data.get("operator")
    # machine_id = data.get("machineId", "")
    process = data.get("process", "")
    shade_variation = data.get("shade_variation", False)
    number_sticker = data.get("number_sticker", False)
    remarks = data.get("remarks", "")
    

    # Save defects to qc_piece_data
    saved_pieces = []
    for defect in defects:
        qc_piece = qc_piece_data.objects.create(
            bundle_no=bundle_no,
            bundle_id=bundle_id,
            jobno=jobno,
            product=product,
            color=color,
            size=size,
            unit=unit,
            line=line,
            seq=seq,
            machine_id=machine_id,
            qc_type=qc_type,
            total_pieces=total_pieces,
            piece_no=piece_no,
            total_mistake=total_mistake,
            mistake_percentage=mistake_percentage,
            category=defect.get("category", ""),
            mistake_name=defect.get("mistake_name", ""),
            mistake_count=defect.get("mistake_count", 0),
            user_id=user_id,
            date=timezone.now()
        )
        saved_pieces.append(qc_piece)

    # If qc_type is 'rowing_qc', save extra info in roving_qc_mistake
    if qc_type == "rowing_qc":
        for qc_piece in saved_pieces:
            roving_qc_mistake.objects.create(
                qc_piece=qc_piece,
                machine_id=machine_id,
                seq=seq,
                operation=process,
                # emb_id=emp_id,  # add if you have embroidery ID
                shade_var=shade_variation,
                num_sticker=number_sticker,
                remark=remarks
            )

    return Response({"status": "success"})


@api_view(["POST"])
def save_final_piece(request):
    try:
        bundle_no = request.data.get("bundle_no")
        bundle_id = request.data.get("bundle_id")
        jobno = request.data.get("jobno")
        product = request.data.get("product")
        color = request.data.get("color")
        size = request.data.get("size")
        unit = request.data.get("unit")
        line = request.data.get("line")
        machine_id = request.data.get("machineId")
        user_id = request.data.get("userId", None)
        seq = request.data.get("seq")
        qc_type = request.data.get("qc_type")
        total_pieces = int(request.data.get("total_pieces", 0))
        checked_piece = int(request.data.get("checked_piece", 0))
        force_save = request.data.get("force_save", False)

        if not bundle_id:
            return Response(
                {"error": "bundle_id is required"},
                status=400
            )

        if total_pieces == 0:
            return Response(
                {"error": "total_pieces cannot be 0"},
                status=400
            )

        if checked_piece < total_pieces and not force_save:
            return Response(
                {
                    "error": "All pieces not checked. Enable force save to continue.",
                    "checked_piece": checked_piece,
                    "total_pieces": total_pieces,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # ✅ UPDATE if exists else CREATE
        obj, created = qc_piece_final.objects.update_or_create(
            bundle_id=bundle_id,
            qc_type=qc_type,
            seq=seq,

            defaults={
                "bundle_no": bundle_no,
                "jobno": jobno,
                "product": product,
                "color": color,
                "size": size,
                "line": line,
                "unit": unit,
                "total_pieces": total_pieces,
                "checked_piece": checked_piece,
                "force_save": force_save,
                "user_id": user_id,
                "machine_id": machine_id,
                "date": timezone.now(),
            }
        )

        return Response(
            {
                "message": "Updated successfully" if not created else "Saved successfully",
                "checked_piece": checked_piece,
                "total_pieces": total_pieces,
                "force_save": force_save,
                "created": created
            },
            status=status.HTTP_200_OK,
        )

    except Exception as e:
        return Response({"error": str(e)}, status=500)


@api_view(["GET"])
def get_last_bundle(request):
    from .models import qc_piece_data, qc_piece_final, roving_qc_mistake

    unit = request.GET.get("unit")
    line = request.GET.get("line")
    qc_type = request.GET.get("qc_type")
    seq = request.GET.get("seq")
    bundle_id = request.GET.get("bundle_id")
    # bundle_id = request.GET.get("bundle_id")

    last = qc_piece_data.objects.filter(
        unit=unit,
        line=line,
        qc_type=qc_type,
        seq__iexact=seq,
        bundle_id=bundle_id
        
    ).order_by("-id").first()

    if not last:
        return Response({"error": "No bundle found"}, status=404)

    bundle_id = last.bundle_id
    piece = last.piece_no

    is_completed = qc_piece_final.objects.filter(bundle_id=bundle_id).exists()

    roving_data = {}

    if qc_type and qc_type.strip().lower() == "rowing_qc":
        mistakes = roving_qc_mistake.objects.filter(qc_piece__bundle_id=last.bundle_id,seq__iexact=seq)
        print("Mistakes count for bundle:", mistakes.count())
        roving_data = {
            "machine_id": mistakes.first().machine_id if mistakes.exists() else None,
            "operation": mistakes.first().operation if mistakes.exists() else None,
            "operator": mistakes.first().emb_id if mistakes.exists() else None,
            "user_id": last.user_id,
            "roving_mistakes": [
                {
                    "machine_id": m.machine_id,
                    "operation": m.operation,
                    "emb_id": m.emb_id,
                    "shade_var": m.shade_var,
                    "num_sticker": m.num_sticker,
                    "remark": m.remark
                }
                for m in mistakes
            ]
        }

        print("roving_data", roving_data)

    return Response({
        "bundle_id": bundle_id,
        "bundle_no": last.bundle_no,
        "jobno": last.jobno,
        "product": last.product,
        "color": last.color,
        "size": last.size,
        "total_pieces": last.total_pieces,
        "piece_no": piece,
        "checked_pieces": piece,
        "is_completed": is_completed,
        #  extra only for roving
        **roving_data
    })



@api_view(["GET"])
def check_bundle_entry_status(request):
    bundle_id = request.GET.get("bundle_id")

    if not bundle_id:
        return Response({"error": "bundle_id required"}, status=400)

    in_data = qc_piece_data.objects.filter(bundle_id=bundle_id).exists()
    in_final = qc_piece_final.objects.filter(bundle_id=bundle_id).exists()

    if in_data and in_final:
        return Response({"status": "both"})  # open ProductionDetails

    elif in_data and not in_final:
        return Response({"status": "in_progress"})  # go to Defects directly

    else:
        return Response({"status": "new"})  # normal flow
    


# def import_machine_details_from_excel(request):
#     file_path = 'C:/Users/Murthy/Desktop/Full App/HF_API/machine.xlsx'

#     try:
#         # Read Excel, header is at row 4 (index 3)
#         df = pd.read_excel(file_path, header=3)

#         # Clean column names
#         df.columns = df.columns.str.strip()

#         required_columns = ['Identity', 'Item', 'Description']

#         missing_cols = [col for col in required_columns if col not in df.columns]
#         if missing_cols:
#             return HttpResponse(f"Error: Missing columns {missing_cols}")

#         # Drop rows with empty required fields
#         df = df.dropna(subset=required_columns)

#         count = 0
#         skipped = 0

#         for _, row in df.iterrows():
#             try:
#                 machine_details.objects.create(
#                     Identity=str(row['Identity']).strip(),
#                     Item=str(row['Item']).strip(),
#                     Description=str(row['Description']).strip()
#                 )
#                 count += 1
#             except Exception as e:
#                 # Likely a unique constraint or DB error
#                 skipped += 1
#                 continue

#         return HttpResponse(f"Success: {count} records imported, {skipped} skipped due to DB constraints")

#     except Exception as e:
#         return HttpResponse(f"Error: {str(e)}")



class MachineListAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        # Get IDs of already allocated machines
        allocated_ids = MachineAllocation.objects.values_list('machine_id', flat=True)
        
        # Exclude allocated machines from the queryset
        unallocated_machines = machine_details.objects.exclude(id__in=allocated_ids)
        
        serializer = MachineSerializer(unallocated_machines, many=True)
        return Response(serializer.data)

# ------------------ Units ------------------
class UnitListAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        if request.query_params.get("app") == "employee_allocation":
            permitted_unit_ids = user_unit_permission.objects.filter(
                user_id=request.user.pk,
                app="employee_allocation",
            ).values_list("unit_id", flat=True)
            units = Unit.objects.filter(id__in=permitted_unit_ids)
        else:
            units = Unit.objects.all()
        serializer = UnitSerializer(units, many=True)
        return Response(serializer.data)

# ------------------ Lines ------------------
class LineListAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        unit_id = request.GET.get("unit")
        if unit_id:
            lines = Line.objects.filter(unit_id=unit_id)
        else:
            lines = Line.objects.all()
        serializer = LineSerializer(lines, many=True)
        return Response(serializer.data)


from django.db.models import Max


def latest_online_allocations_by_employee(allocations):
    latest_by_employee = {}
    for allocation in allocations:
        latest_by_employee.setdefault(str(allocation.emp_code), allocation)
    return {
        emp_code: allocation
        for emp_code, allocation in latest_by_employee.items()
        if allocation.status
    }

from django.db.models import Count, Q
class MachineAllocationAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        unit_id = request.GET.get("unit")
        line_id = request.GET.get("line")
        selected_date = parse_date(request.GET.get("date", "") or "")
        if request.GET.get("date") and selected_date is None:
            return Response({"error": "date must use YYYY-MM-DD format"}, status=400)
        selected_date = selected_date or timezone.now().date()

        # Step 1: Get latest allocation id per machine
        latest_ids = MachineAllocation.objects.values('machine').annotate(
            latest_id=Max('id')
        ).values_list('latest_id', flat=True)

        # Step 2: Fetch only those latest allocations
        allocations = MachineAllocation.objects.filter(id__in=latest_ids)

        # Step 3: Apply filters if needed
        if unit_id:
            allocations = allocations.filter(unit=unit_id)
        if line_id:
            allocations = allocations.filter(line=line_id)

        unit_dept_map = {
            "1": "UNIT-1",
            "2": "UNIT-2",
            "3": "UNIT-3",
            "4": "UNIT-4",
            "5": "Training Instutite",
            "6": "UNIT-6",
        }

        dept_name = unit_dept_map.get(str(unit_id))
        
        details = HrWrkdtlsnew.objects.using('main').filter(
            sc='s',
            category='Tailor',
            dept=dept_name
        ).aggregate(
            present_count=Count('code', filter=Q(prab='Present')),
            absent_count=Count('code', filter=Q(prab='Absent'))
        )

        # -------------------------------------------------------------
        # ✅ TODAY ALLOCATED UNIQUE EMPLOYEES COUNT (Optimized Query)
        # -------------------------------------------------------------
        # 1. MachineAllocation-il irukkira machine IDs-ah eduthukolla vom
        filtered_machine_ids = allocations.values_list('machine_id', flat=True)

        # 2. Antha machines-ku selected_date-il allocate aana latest employee records-ah filter seiyvom
        # Subquery or efficient grouping moolam active allocations count edukkalam
        active_emp_subquery = (
            emp_allocate.objects
            .filter(
                machine_id__in=filtered_machine_ids,
                date__date=selected_date
            )
        )
        if unit_id:
            active_emp_subquery = active_emp_subquery.filter(unit=unit_id)
        if line_id:
            active_emp_subquery = active_emp_subquery.filter(line=line_id)

        # Ovvoru machine-kkum antha date-il ulla latest allocation record-ah eduthu, 
        # athil status=True (or active) irukkura unique employees count-ai kandu pidikkirathu.
        latest_emp_ids_per_machine = (
            active_emp_subquery
            .values('machine_id')
            .annotate(max_id=Max('id'))
            .values_list('max_id', flat=True)
        )

        today_allocated_emp_count = (
            emp_allocate.objects
            .filter(id__in=latest_emp_ids_per_machine, status=True)  # status active-ah iruppavargal mattum
            .values('emp_code')
            .distinct()
            .count()
        )
        # -------------------------------------------------------------

        serializer = MachineAllocationSerializer(
            allocations,
            many=True,
            context={"selected_date": selected_date},
        )
        
        return Response({
            "allocate_emp_count": allocations.count(), 
            "today_allocated_employee_count": today_allocated_emp_count, 
            "allocations": serializer.data,
            "present_count": details["present_count"],
            "absent_count": details["absent_count"],
        })

    def post(self, request):
        machines = request.data.get("machine_id")  # use `machine_id` consistently
        unit_id = request.data.get("unit")
        line_id = request.data.get("line")

        if not machines or not unit_id or not line_id:
            return Response({"error": "machine_id, unit and line are required"}, status=400)

        if not isinstance(machines, list):
            machines = [machines]

        created_allocations = []

        for m_id in machines:
            serializer = MachineAllocationSerializer(data={
                "machine_id": m_id,
                "unit": unit_id,
                "line": line_id
            })
            if serializer.is_valid():
                allocation = serializer.save()
                created_allocations.append(MachineAllocationSerializer(allocation).data)
            else:
                return Response(serializer.errors, status=400)

        return Response(created_allocations, status=201)

class MachineAllocationDetailAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self, pk):
        try:
            return MachineAllocation.objects.get(pk=pk)
        except MachineAllocation.DoesNotExist:
            return None

    def delete(self, request, pk):
        allocation = self.get_object(pk)
        if not allocation:
            return Response({"error": "Not found"}, status=404)
        allocation.delete()
        return Response({"message": "Deleted successfully"}, status=204)


class EmployeeAPIView(APIView):
    def get(self, request):
        include_online = request.query_params.get("include_online") == "true"
        selected_date = parse_date(request.query_params.get("date", "") or "")
        if request.query_params.get("date") and selected_date is None:
            return Response({"error": "date must use YYYY-MM-DD format"}, status=400)
        selected_date = selected_date or timezone.now().date()
        
        online_allocations = {}
        if include_online:
            allocations = emp_allocate.objects.filter(
                date__date=selected_date,
            ).select_related("machine").order_by("-date", "-id")
            for emp_code, allocation in latest_online_allocations_by_employee(allocations).items():
                online_allocations[emp_code] = {
                    "allocation_id": allocation.id,
                    "machine_id": allocation.machine_id,
                    "machine_identity": allocation.machine.Identity,
                    "unit": allocation.unit,
                    "line": allocation.line,
                }
        else:
            today = timezone.now().date()
            online_emp_codes = list(
                emp_allocate.objects.filter(
                    date__date=today,
                    status=True
                ).values_list("emp_code", flat=True)
            )

        # employees = Empwisesal.objects.using('main').filter(status='working',shift_contract='S')
        employees = Empwisesal.objects.using('main').filter(
            status='working'
        ).filter(
            Q(shift_contract='S') |
            Q(shift_contract='C', pcsrate='yes')
        )
        contractors = Cont_employee.objects.using("default").all()
        
        if not include_online:
            employees = employees.exclude(code__in=online_emp_codes)
            contractors = contractors.exclude(code__in=online_emp_codes)
            
        employees = employees.values('code', 'name', 'photo', 'dept', 'shift_contract', 'pcsrate')

        staff_url = settings.STAFF_IMAGES_URL.rstrip('/')

        data = []

        # 1. Empwisesal data
        for emp in employees:
            photo_url = None
            if emp.get('photo'):
                filename = emp['photo'].split('\\')[-1]
                photo_url = f"https://hfapi.herofashion.com/{staff_url}/{filename}"

            employee_data = {
                "code": emp['code'],
                "name": emp['name'],
                "dept": emp['dept'],  # already string in this table
                "photo": photo_url,
                "source": "empwisesal",
                # Empwisesal.Shift_Contract: S = Shift, C = Contract
                "emp_type": (emp.get('shift_contract') or 'S').strip().upper() or 'S',
                "pcsrate": (emp.get('pcsrate') or '').strip().lower() == 'yes',
            }
            if include_online:
                employee_data["online_allocation"] = online_allocations.get(str(emp["code"]))
            data.append(employee_data)

        # 2. Contractor employees (Cont_employee + MasContract)
        # Prefetch contractors from the 'main' database into a dictionary for fast lookup
        contract_ids = list(
            contractors.values_list('con_id', flat=True).distinct()
        )
        contract_map = {
            c.contract_id: c for c in MasContract.objects.using('main').filter(contract_id__in=contract_ids,act='Y')
        }

        for emp in contractors:
            contractor_obj = contract_map.get(emp.con_id)
            contractor_name = contractor_obj.contract_des if contractor_obj else ""
            
            employee_data = {
                "code": emp.code,
                "name": f"{emp.name} ({contractor_name})" if contractor_name else emp.name,
                "dept": contractor_name,  # Mas_contract contractor description/name
                "photo": None,
                "source": "contract_employee",
                "emp_type": "C",
                "pcsrate": False,
            }
            if include_online:
                employee_data["online_allocation"] = online_allocations.get(str(emp.code))
            data.append(employee_data)

        return Response(data)

class Employee_and_staffAPIView(APIView):
    def get(self, request):
        employees = VueUser.objects.using('main').values('code', 'name', 'photo', 'wunit')
        
        staff_url = settings.STAFF_IMAGES_URL.rstrip('/')

        data = []
        for emp in employees:
            photo_url = None
            if emp.get('photo'):
                filename = emp['photo'].split('\\')[-1]
                photo_url = f"https://hfapi.herofashion.com/{staff_url}/{filename}"

            data.append({
                "code": emp['code'],
                "name": emp['name'],
                "dept": emp['wunit'],
                "photo": photo_url,
            })

        return Response(data)

from .models import MasContract, Cont_employee
from .serializers import MasContractSerializer, ContEmployeeSerializer

@api_view(['GET'])
def contract_list_api(request):
    # contracts = MasContract.objects.using('main').all().order_by('contract_id')
    contracts = MasContract.objects.using('main').filter(act='Y').order_by('contract_id')
    serializer = MasContractSerializer(contracts, many=True)
    return Response(serializer.data)

@api_view(['GET', 'POST'])
def employee_list_create_api(request):
    """List all employees or create a new one using 'default' database"""
    if request.method == 'GET':
        employees = Cont_employee.objects.using('default').all().order_by('-id')
        serializer = ContEmployeeSerializer(employees, many=True)
        return Response(serializer.data)

    elif request.method == 'POST':
        serializer = ContEmployeeSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


from django.conf import settings
from django.contrib.auth import get_user_model
from rest_framework.views import APIView
from rest_framework.response import Response

from .models import VueUser

User = get_user_model()


class Employee_and_staff_login_APIView(APIView):
    def get(self, request):

        usernames = (
            User.objects
            .values_list("username", flat=True)
        )

        # Numeric usernames மட்டும்
        employee_codes = [int(u) for u in usernames if str(u).isdigit()]

        employees = (
            VueUser.objects.using("main")
            .exclude(code__in=employee_codes)
            .values("code", "name", "photo", "wunit")
        )

        staff_url = settings.STAFF_IMAGES_URL.rstrip("/")

        data = []
        for emp in employees:
            photo_url = None

            if emp.get("photo"):
                filename = emp["photo"].split("\\")[-1]
                photo_url = f"https://hfapi.herofashion.com/{staff_url}/{filename}"

            data.append({
                "code": emp["code"],
                "name": emp["name"],
                "dept": emp["wunit"],
                "photo": photo_url,
            })

        return Response(data)

        # usernames = (
        #     User.objects
        #     .values_list("username", flat=True)
        # )

        # # Numeric usernames மட்டும்
        # employee_codes = [int(u) for u in usernames if str(u).isdigit()]

        # employees = (
        #     VueUser.objects.using("main")
        #     .exclude(code__in=employee_codes)
        #     .values("code", "name", "photo", "wunit")
        # )

        # staff_url = settings.STAFF_IMAGES_URL.rstrip("/")

        # data = []
        # for emp in employees:
        #     photo_url = None

        #     if emp.get("photo"):
        #         filename = emp["photo"].split("\\")[-1]
        #         photo_url = f"https://hfapi.herofashion.com/{staff_url}/{filename}"

        #     data.append({
        #         "code": emp["code"],
        #         "name": emp["name"],
        #         "dept": emp["wunit"],
        #         "photo": photo_url,
        #     })

        # return Response(data)

def resolve_emp_type(emp_code, given=None):
    """S = Shift, C = Contract. Empwisesal.Shift_Contract wins; contract employees are C."""
    code = str(emp_code or '').strip()
    if code:
        value = None
        try:  # Empwisesal.code is numeric; contract codes may not be
            value = (
                Empwisesal.objects.using('main')
                .filter(code=code)
                .values_list('shift_contract', flat=True)
                .first()
            )
        except (ValueError, TypeError):
            value = None
        if value and str(value).strip().upper() in ('S', 'C'):
            return str(value).strip().upper()
        if Cont_employee.objects.using('default').filter(code=code).exists():
            return 'C'
    given = str(given or '').strip().upper()
    return given if given in ('S', 'C') else 'S'


def log_online_offline(allocation_ids, is_online):
    """Record each online/offline change of an emp_allocate row."""
    if not allocation_ids:
        return
    when = timezone.now()
    emp_online_offline_data.objects.bulk_create([
        emp_online_offline_data(
            allocate_id=allocation_id,
            is_online=bool(is_online),
            is_offline=not is_online,
            date=when,
        )
        for allocation_id in allocation_ids
    ])


class EmpAllocateAPIView(APIView):

    def post(self, request):
        data = request.data

        print("data =", data)

        emp_data = data.get("emp_code")

        if isinstance(emp_data, dict):
            emp_code = emp_data.get("empCode")
            machine_id = emp_data.get("mId")
            jobno = emp_data.get("jobno")
            top_bottom = emp_data.get("top_bottom")
            sequence = emp_data.get("sequence")
        else:
            emp_code = emp_data
            machine_id = data.get("machine_id")
            jobno = data.get("jobno")
            top_bottom = data.get("top_bottom")
            sequence = data.get("sequence")

        unit = data.get("unit")
        line = data.get("line")
        status = data.get("status", 1)

        # -------------------------
        # VALIDATION
        # -------------------------

        if not emp_code or not machine_id:
            return Response(
                {"error": "emp_code and machine_id are required"},
                status=400
            )

        # selected_date = parse_date(data.get("date", "") or "")
        # if data.get("date") and selected_date is None:
        #     return Response({"error": "date must use YYYY-MM-DD format"}, status=400)
        # selected_date = selected_date or timezone.localdate()
        # allocation_time = (
        #     timezone.localtime(timezone.now())
        #     if settings.USE_TZ
        #     else timezone.now()
        # ).replace(
        #     year=selected_date.year,
        #     month=selected_date.month,
        #     day=selected_date.day,
        # )
        date_value = data.get("date")

        if date_value:
            parsed_datetime = parse_datetime(str(date_value))

            if parsed_datetime is not None:
                selected_date = parsed_datetime.date()
                allocation_time = parsed_datetime

            else:
                selected_date = parse_date(str(date_value))

                if selected_date is None:
                    return Response(
                        {
                            "error": (
                                "Invalid date format. Use "
                                "YYYY-MM-DD or "
                                "YYYY-MM-DD HH:MM:SS"
                            )
                        },
                        status=400
                    )

                # Date-only input: use the current time
                now = (
                    timezone.localtime(timezone.now())
                    if settings.USE_TZ
                    else timezone.now()
                )

                allocation_time = now.replace(
                    year=selected_date.year,
                    month=selected_date.month,
                    day=selected_date.day,
                )

        else:
            selected_date = timezone.now().date()

            allocation_time = (
                timezone.localtime(timezone.now())
                if settings.USE_TZ
                else timezone.now()
            )

        # Handle timezone-aware and naive datetime values
        if settings.USE_TZ:
            if timezone.is_naive(allocation_time):
                allocation_time = timezone.make_aware(
                    allocation_time,
                    timezone.get_current_timezone()
                )
        else:
            if timezone.is_aware(allocation_time):
                allocation_time = timezone.make_naive(
                    allocation_time,
                    timezone.get_current_timezone()
                )

        # ==================================================
        # STATUS UPDATE (ONLINE / OFFLINE)
        # ==================================================

        if "status" in data and sequence is None:
            allocation_query = emp_allocate.objects.filter(
                emp_code=emp_code,
                machine_id=machine_id,
                date__date=selected_date,
                unit=unit,
                line=line
            )
            allocation_id = data.get("allocation_id")
            if allocation_id:
                allocation_query = allocation_query.filter(id=allocation_id)
            allocation = allocation_query.order_by("-id").first()

            if not allocation:
                return Response(
                    {"error": "Allocation not found"},
                    status=404
                )

            new_status = bool(int(status))
            with transaction.atomic():
                changed = allocation.status != new_status
                allocation.status = new_status
                allocation.save(update_fields=["status"])
                if changed:
                    log_online_offline([allocation.id], new_status)

            return Response({
                "message": "Status updated successfully",
                "status": allocation.status
            })

        # ==================================================
        # NEW ALLOCATION
        # ==================================================

        if not unit or not line:
            return Response(
                {"error": "unit and line are required"},
                status=400
            )
        
        same_allocation = emp_allocate.objects.filter(
            emp_code=emp_code,
            machine_id=machine_id,
            jobno=jobno,
            top_bottom=top_bottom,
            seq=sequence,
            date__date=selected_date,
            line=line,
            unit=unit
        ).order_by("-date", "-id").first()

        # -------------------------
        # EMPLOYEE ALREADY ONLINE ?
        # -------------------------
        latest_employee = emp_allocate.objects.filter(
            emp_code=emp_code,
            unit=unit,
            line=line,
            date__date=selected_date
        ).order_by("-date", "-id").first()
        latest_machine = emp_allocate.objects.filter(
            machine_id=machine_id,
            unit=unit,
            line=line,
            date__date=selected_date
        ).order_by("-date", "-id").first()
        print("Selected date:", selected_date, unit, line)

        if (
            same_allocation
            and same_allocation.status
            and latest_employee
            and latest_machine
            and same_allocation.id == latest_employee.id == latest_machine.id
        ):
            return Response({
                "message": "Already allocated today && Online process successfully",
            })

        if latest_employee and latest_employee.status:
            return Response(
                {
                    "error": f"Employee {emp_code} already assigned and online"
                },
                status=400
            )

        # -------------------------
        # MACHINE ALREADY ONLINE ?
        # -------------------------
        if latest_machine and latest_machine.status:
            return Response(
                {
                    "error": f"Machine {machine_id} already allocated and online"
                },
                status=400
            )

        with transaction.atomic():
            return self._create_allocation(
                emp_code, machine_id, unit, line, jobno, top_bottom, sequence,
                selected_date, allocation_time, emp_data, data,
            )

    def _create_allocation(
        self, emp_code, machine_id, unit, line, jobno, top_bottom, sequence,
        selected_date, allocation_time, emp_data, data,
    ):
        # Rows going offline because this employee or machine is moved
        going_offline = emp_allocate.objects.filter(
            date__date=selected_date,
            line=line,
            unit=unit,
            status=True,
        ).filter(Q(emp_code=emp_code) | Q(machine_id=machine_id))
        offline_ids = list(going_offline.values_list("id", flat=True))
        if offline_ids:
            # A new allocation is not an online/offline change: no history row.
            emp_allocate.objects.filter(id__in=offline_ids).update(status=False)

        # -------------------------
        # ALWAYS CREATE NEW ROW
        # -------------------------
        allocation = emp_allocate.objects.create(
            emp_code=emp_code,
            machine_id=machine_id,
            unit=unit,
            line=line,
            status=True,
            jobno=jobno,
            top_bottom=top_bottom,
            seq=sequence,
            date=allocation_time,
            emp_type=resolve_emp_type(
                emp_code,
                emp_data.get("emp_type") if isinstance(emp_data, dict) else data.get("emp_type"),
            ),
        )

        # -------------------------
        # SAVE SEQUENCES
        # -------------------------
        steps = []

        if sequence:
            steps = [
                s.strip()
                for s in sequence.split(",")
                if s.strip()
            ]

        sequence_objects = [
            sequency_data(
                emp_allocate_id=allocation,
                seq=step,
                jobno=jobno,
                top_bottom=top_bottom,
                date=allocation_time
            )
            for step in steps
        ]

        if sequence_objects:
            sequency_data.objects.bulk_create(sequence_objects)

        return Response({
            "message": "Saved successfully",
            "allocation_id": allocation.id,
            "steps_saved": len(steps)
        })


@api_view(['GET'])
def get_process_sequence(request):
    jobno = request.query_params.get('jobno')
    topbottom_des = request.query_params.get('topbottom_des')

    if not jobno or not topbottom_des:
        return Response({"error": "jobno and topbottom_des are required"}, status=400)

    queryset = VueProcessSequence.objects.using('demo').filter(jobno=jobno, topbottom_des=topbottom_des).order_by('sl')
    serializer = VueProcessSequenceSerializer(queryset, many=True)
    return Response(serializer.data)




@api_view(['GET'])
def get_machine_employee(request, identity):
    print("identity", identity)

    try:
        unit = request.query_params.get('unit')
        line = request.query_params.get('line')
        jobno = request.query_params.get('jobno')
        topbottom_des = request.query_params.get('topbottom_des')
        bundleNo = request.query_params.get('bundleNo')

        print("unit==", unit, "line==", line)

        identity = identity.rstrip('/')
        # today = now().date()
        today = timezone.now().date()
        
        #  Step 1: Get line_id from Line table
        line_obj = Line.objects.filter(
            unit_id=unit,
            line_number=line
        ).first()

        if not line_obj:
            return Response({
                "error": "Line not found",
                "has_data": False,
                "processes": []
            }, status=404)

        #  Step 2: Match EVERYTHING in one query
        last_entry = emp_allocate.objects.select_related('machine').filter(
            machine__Identity__iexact=identity,
            date__date=today,
            unit=unit,
            line=line_obj.id   # FK match
        ).order_by('-id').first()

        #  If not match → Machine not found
        if not last_entry:
            return Response({
                "error": "Machine not found",
                "has_data": False,
                "processes": []
            }, status=404)

        machine = last_entry.machine

        # ---------------- EMPLOYEE ----------------
        emp_code = last_entry.emp_code
        emp_name = None
        photo_url = "https://www.example.com/default-profile.png"

        employee = Empwisesal.objects.using('main').filter(
            status='working',
            code=emp_code
        ).first()

        if employee:
            emp_name = employee.name
            if employee.photo:
                filename = employee.photo.split('\\')[-1]
                staff_url = settings.STAFF_IMAGES_URL.rstrip('/')
                photo_url = f"https://hfapi.herofashion.com/{staff_url}/{filename}"

        # ---------------- PROCESSES ----------------
        processes = []

        if jobno and topbottom_des:
            seq_match = list(
                qc_piece_final.objects.filter(
                    jobno=jobno,
                    product=topbottom_des,
                    bundle_no=bundleNo
                ).values_list('seq', flat=True)
            )

            # queryset = VueProcessSequence.objects.using('demo').filter(
            #     jobno=jobno,
            #     topbottom_des=topbottom_des,
            #     mc=machine.mcgrp
            # ).exclude(
            #     process_des__in=seq_match
            # ).order_by('sl')

            # processes = [
            #     {
            #         "sl": p.sl,
            #         "sl1": p.sl1,
            #         "prsid": p.prsid,
            #         "process_des": p.process_des,
            #         "mc": p.mc
            #     }
            #     for p in queryset
            # ]

            queryset = sequency_data.objects.filter(
                jobno=jobno,
                top_bottom=topbottom_des,
                emp_allocate_id=last_entry.id
            )
            processes = [
                {
                    # "sl": p.sl,
                    # "sl1": p.sl1,
                    # "prsid": p.prsid,
                    # "process_des": p.seq,
                    "process_des": last_entry.seq,
                    # "mc": p.mc
                }
                # for p in queryset
            ]

        # ---------------- RESPONSE ----------------
        return Response({
            "machine_identity": machine.Identity,
            "machine_id": machine.id,
            "mcgrp": machine.mcgrp,
            "emp_code": emp_code,
            "employee_name": emp_name,
            "emp_photo": photo_url,
            "has_data": True,
            "processes": processes
        })

    except Exception as e:
        print("ERROR:", str(e))
        return Response({
            "error": "Internal server error",
            "has_data": False,
            "processes": []
        }, status=500)



from django.db.models import Max

class MachineTransferListCreateAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_permitted_unit_ids(self, user):
        return user_unit_permission.objects.filter(
            user_id=user.pk,
            app="machine_transfer",
        ).values_list("unit_id", flat=True)

    def get(self, request):
        # Step 1: Get latest allocation id per machine
        latest_ids = MachineAllocation.objects.values('machine').annotate(
            latest_id=Max('id')
        ).values_list('latest_id', flat=True)

        # Step 2: Fetch only those latest allocations
        allocations = MachineAllocation.objects.filter(
            id__in=latest_ids,
            unit_id__in=self.get_permitted_unit_ids(request.user),
        ).select_related('machine', 'unit', 'line')

        serializer = MachineTrasnsferSerializer(allocations, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = MachineTrasnsferSerializer(data=request.data)
        if serializer.is_valid():
            # latest_ids = MachineAllocation.objects.values("machine").annotate(
            #     latest_id=Max("id")
            # ).values_list("latest_id", flat=True)
            # source_is_permitted = MachineAllocation.objects.filter(
            #     id__in=latest_ids,
            #     unit_id__in=self.get_permitted_unit_ids(request.user),
            #     machine_id=serializer.validated_data["machine"].pk,
            # ).exists()
            # if not source_is_permitted:
            #     return Response(
            #         {"machine_id": ["You do not have permission to transfer this machine."]},
            #         status=status.HTTP_403_FORBIDDEN,
            #     )
            machine_online = emp_allocate.objects.filter(
                machine_id=serializer.validated_data["machine"].pk,
                date__date=timezone.now(),
                status=True
            ).exists()

            if machine_online:
                return Response(
                    {"machine_id": ["Machine is online, cannot transfer"]},
                    status=status.HTTP_403_FORBIDDEN,
                )
            serializer.save()  # Allows multiple allocations per day
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class MachineTransferDetailAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self, request, pk):
        permitted_unit_ids = user_unit_permission.objects.filter(
            user_id=request.user.pk,
            app="machine_transfer",
        ).values_list("unit_id", flat=True)
        return get_object_or_404(
            MachineAllocation.objects.filter(unit_id__in=permitted_unit_ids),
            pk=pk,
        )

    def get(self, request, pk):
        allocation = self.get_object(request, pk)
        serializer = MachineTrasnsferSerializer(allocation)
        return Response(serializer.data)

    def put(self, request, pk):
        allocation = self.get_object(request, pk)
        serializer = MachineTrasnsferSerializer(allocation, data=request.data)
        if serializer.is_valid():
            if not user_unit_permission.objects.filter(
                user_id=request.user.pk,
                app="machine_transfer",
                unit_id=serializer.validated_data["unit"].pk,
            ).exists():
                return Response(
                    {"unit": ["You do not have machine transfer permission for this unit."]},
                    status=status.HTTP_403_FORBIDDEN,
                )
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def patch(self, request, pk):
        allocation = self.get_object(request, pk)
        serializer = MachineTrasnsferSerializer(allocation, data=request.data, partial=True)
        if serializer.is_valid():
            target_unit = serializer.validated_data.get("unit", allocation.unit)
            if not user_unit_permission.objects.filter(
                user_id=request.user.pk,
                app="machine_transfer",
                unit_id=target_unit.pk,
            ).exists():
                return Response(
                    {"unit": ["You do not have machine transfer permission for this unit."]},
                    status=status.HTTP_403_FORBIDDEN,
                )
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        allocation = self.get_object(request, pk)
        allocation.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


@csrf_exempt
def machine_status_api(request):

    if request.method == "POST":
        try:
            data = json.loads(request.body)
            identity = data.get("machine_id")
            mode = data.get("mode")   # NEW
        except:
            return JsonResponse({"error": "Invalid JSON"}, status=400)

    elif request.method == "GET":
        identity = request.GET.get("Identity")
        mode = request.GET.get("mode")

    else:
        return JsonResponse({"error": "Only GET and POST allowed"}, status=405)

    if not identity:
        return JsonResponse({"error": "Identity is required"}, status=400)

    machine = machine_details.objects.get(Identity__iexact=identity.strip())

    today = timezone.now().date()

    allocation = (
        emp_allocate.objects
        .filter(machine=machine, date__date=today)
        .order_by("-id")
        .first()
    )

    if not allocation:
        return JsonResponse({
            "message": "Machine not allocated today"
        })

    # Needle scan
    if mode == "needle":
        if allocation.status:
            return JsonResponse({
                "message": "Machine is online",
                "emp_code": allocation.emp_code,
                "unit": allocation.unit,
                "line": allocation.line
            })

        return JsonResponse({
            "message": "Machine is offline"
        })

    # Allocation scan
    if allocation.status:
        return JsonResponse({
            "message": "Machine already allocated",
            "emp_code": allocation.emp_code,
            "unit": allocation.unit,
            "line": allocation.line
        })

    return JsonResponse({
        "message": "Machine is offline"
    })


@csrf_exempt
def needle_details_api(request):

    if request.method != "POST":
        return JsonResponse({"error": "Only POST allowed"}, status=405)

    try:
        data = json.loads(request.body)

        machine = data.get("machine_id")
        emp_code = data.get("emp_code")  # optional (frontend add pannala na empty)
        line = data.get("line")
        unit = data.get("unit")
        count = data.get("count", 0)
        needle_changed = data.get("needle_changed", 0)

    except Exception as e:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    #  validation
    if not machine:
        return JsonResponse({"error": "machine_id is required"}, status=400)

    # needle change illa na count = 0
    if not needle_changed:
        count = 0

    #  save
    Needle_change.objects.create(
        machine=machine,
        emp_code=emp_code if emp_code else "",
        line=line,
        unit=unit,
        n_count=count
    )

    return JsonResponse({
        "message": "Needle details saved successfully"
    })



def get_order_measurements(request):
    ordid = request.GET.get('ordid')
    topbottom = request.GET.get('TopBottom_des')
    siz = request.GET.get('siz')

    with connections['demo'].cursor() as cursor:
        cursor.execute(
            """
            EXEC usp_GetOrderMeasurements
                @ordid=%s,
                @TopBottom_des=%s,
                @siz=%s
            """,
            [ordid, topbottom, siz]
        )

        columns = [col[0] for col in cursor.description]
        rows = cursor.fetchall()

    result = [
        dict(zip(columns, row))
        for row in rows
    ]

    return JsonResponse({
        "status": "success",
        "data": result
    })



@csrf_exempt
def save_measurement(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)

            jobno = data.get("jobNo")
            bundle_no = data.get("bundleNo")
            bundle_id = data.get("bundle_id")
            measurement_dtls = data.get("measurement_dtls")
            bf_ironing = data.get("bf_ironing")
            af_ironing = data.get("af_ironing")

            update_fields = {}

            # only update if NOT null
            if data.get("reading1") is not None:
                update_fields["reading1"] = data.get("reading1")

            if data.get("reading2") is not None:
                update_fields["reading2"] = data.get("reading2")

            if data.get("reading3") is not None:
                update_fields["reading3"] = data.get("reading3")

            if data.get("pcs_no_r1") is not None:
                update_fields["pcs_no_r1"] = data.get("pcs_no_r1")

            if data.get("pcs_no_r2") is not None:
                update_fields["pcs_no_r2"] = data.get("pcs_no_r2")

            if data.get("pcs_no_r3") is not None:
                update_fields["pcs_no_r3"] = data.get("pcs_no_r3")

            obj, created = cut_sample_data.objects.update_or_create(
                jobno=jobno,
                bundle_no=bundle_no,
                bundle_id=bundle_id,
                bf_ironing=bf_ironing,
                af_ironing=af_ironing,
                measurement_dtls=measurement_dtls,
                defaults={
                    "product": data.get("product"),
                    "color": data.get("colour"),
                    "size": data.get("size"),
                    "title": data.get("title"),
                    "measurement": data.get("measurement"),
                    **update_fields
                }
            )

            return JsonResponse({
                "status": "success",
                "created": created,
                "id": obj.id
            })

        except Exception as e:
            return JsonResponse({
                "status": "error",
                "message": str(e)
            })
        

@csrf_exempt
def final_save_measurement(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)

            obj = cut_sample_data_final.objects.create(
                jobno=data.get("jobNo"),
                bundle_no=data.get("bundleNo"),
                bundle_id=data.get("bundle_id"),
                product=data.get("product"),
                color=data.get("colour"),
                size=data.get("size"),

                bf_ironing=data.get("bf_ironing"),
                af_ironing=data.get("af_ironing"),

                # force save = 1 when button clicked
                force_save=True if data.get("force_save") else False
            )

            return JsonResponse({
                "status": "success",
                "id": obj.id
            })

        except Exception as e:
            return JsonResponse({
                "status": "error",
                "message": str(e)
            })


@csrf_exempt
def check_ironing_status(request):
    if request.method == "GET":
        jobno = request.GET.get("jobno")
        bundle_no = request.GET.get("bundle_no")

        try:
            qs = cut_sample_data_final.objects.filter(
                jobno=jobno,
                bundle_no=bundle_no
            )

            #  No record
            if not qs.exists():
                return JsonResponse({
                    "status": "new",
                    "bf_ironing": False,
                    "af_ironing": False
                })

            # CHECK FULL HISTORY
            bf_done = qs.filter(bf_ironing=True).exists()
            af_done = qs.filter(af_ironing=True).exists()

            return JsonResponse({
                "status": "exists",
                "bf_ironing": bf_done,
                "af_ironing": af_done
            })

        except Exception as e:
            return JsonResponse({
                "status": "error",
                "message": str(e)
            })
        

@api_view(['GET'])
def get_existing_measurements(request):
    bundle_id = request.GET.get('bundle_id')
    product = request.GET.get('product')
    bf_ironing = request.GET.get('bf_ironing')
    af_ironing = request.GET.get('af_ironing')

    bf_ironing = True if bf_ironing in ["true", "1", True] else False
    af_ironing = True if af_ironing in ["true", "1", True] else False

    data = cut_sample_data.objects.filter(
        bundle_id=bundle_id,
        product=product,
        bf_ironing=bf_ironing,
        af_ironing=af_ironing
    )

    result = []
    for d in data:
        result.append({
            "title": d.title,
            "measurement_dtls": d.measurement_dtls,
            "measurement": d.measurement,
            "pcs_no_r1": d.pcs_no_r1,
            "pcs_no_r2": d.pcs_no_r2,
            "pcs_no_r3": d.pcs_no_r3,
            "reading1": d.reading1,
            "reading2": d.reading2,
            "reading3": d.reading3,
        })

    return Response({"data": result})

########## cutting measurement start ############


@require_GET
def unit_get_cutting_measurements(request):
    """Measurement flow of a scanned bundle (read only).

    Trs_MCutStickerProd (BundID) gives JobNo, TBID and MTYPE. Those pick the
    MeasurementEntry rows, which decide what is measured and in which order.
    Standard / tolerance come from mmst_assign for the bundle's size.
    """
    bundle_id = str(request.GET.get("sl") or "").strip()

    def error(message, status_code):
        return JsonResponse({
            "status": "error",
            "message": message,
            "data": [],
        }, status=status_code)

    if not bundle_id:
        return error("Bundle ID is required", 400)

    bundle = TrsMcutstickerprod.objects.using("demo").filter(
        bundid=bundle_id
    ).first()
    if not bundle:
        return error(f"Bundle ID {bundle_id} not found", 404)
    if str(bundle.scan or "").strip() != "1":
        return error(f"Bundle ID {bundle_id} is not scanned yet", 400)

    jobno = str(bundle.jobno or "").strip()
    mtype = str(bundle.mtype or "").strip()
    if not mtype:
        return error(f"MTYPE is empty for this bundle (Job No: {jobno})", 400)

    top_bottom = str(
        MasTopbottom.objects.using("main")
        .filter(topbottom_id=bundle.tbid)
        .values_list("topbottom_des", flat=True)
        .first() or ""
    ).strip()
    if not top_bottom:
        return error(f"Top / Bottom not found for TBID {bundle.tbid}", 404)

    size_name = str(
        Msizes.objects.using("test")
        .filter(id=bundle.sizid)
        .values_list("name", flat=True)
        .first() or ""
    ).strip()

    entries = list(MeasurementEntry.objects.filter(
        order_no__iexact=jobno,
        top_bottom__iexact=top_bottom,
        type__iexact=mtype,
    ).order_by("id"))
    if not entries:
        return error(
            "Please create your Measurement Flow Assign "
            f"(Job No: {jobno}, Top/Bottom: {top_bottom}, Type: {mtype})",
            404,
        )

    def entry_number_key(entry_no):
        try:
            set_no, item_no = str(entry_no).split("-", 1)
            return int(set_no), int(item_no)
        except (TypeError, ValueError):
            return float("inf"), float("inf")

    standards = {}
    for std in MmstAssign.objects.using("demo").filter(
        ordno=jobno,
        tbid=bundle.tbid,
        ty=mtype,
        name=size_name,
    ).values("measurdtls", "meas", "tol"):
        standards.setdefault(
            str(std["measurdtls"] or "").strip().lower(), std
        )

    rows = {}
    seen_fields = set()
    for entry in entries:
        measurement = str(entry.measurement or "").strip()
        key = measurement.lower()
        group = str(entry.group or "").strip().upper()
        d_type = str(entry.d_type or "STD").strip().upper()

        # The same flow can be saved more than once; keep the first copy.
        if (key, group, d_type) in seen_fields:
            continue
        seen_fields.add((key, group, d_type))

        if key not in rows:
            std = standards.get(key, {})
            rows[key] = {
                "sl": bundle.bundid,
                "jobno": jobno,
                "planno": bundle.planno,
                "TopBottom_id": bundle.tbid,
                "TopBottom_des": top_bottom,
                "mtype": mtype,
                "Clrcombo": bundle.comboclr,
                "LotNo": bundle.lotno,
                "Name": size_name,
                "Ratio": bundle.ratio,
                "Pc": bundle.pc,
                "bdl": bundle.bdl,
                "measurdtls": measurement,
                "meas": std.get("meas"),
                "tol": std.get("tol"),
                "mes_order": entry.mes_order,
                "saved_entry_numbers": [],
                "skip_fields": [],
            }
        row = rows[key]

        if entry.skip_mes or str(entry.entry_no).strip() == "0":
            row["skip_fields"].append(
                group.lower() if d_type == "STD"
                else f"{group}_{d_type}".lower()
            )
            continue

        row["saved_entry_numbers"].append({
            "entry_no": entry.entry_no,
            "group": group,
            "d_type": d_type,
        })

    # A measurement with every field skipped has nothing to enter.
    data = [row for row in rows.values() if row["saved_entry_numbers"]]
    for row in data:
        row["saved_entry_numbers"].sort(
            key=lambda item: entry_number_key(item["entry_no"])
        )
    data.sort(key=lambda row: (
        row["mes_order"] or float("inf"),
        entry_number_key(row["saved_entry_numbers"][0]["entry_no"]),
    ))

    if not data:
        return error("All measurements are skipped for this flow", 404)

    return JsonResponse({
        "status": "success",
        "plan_no": bundle.planno or "",
        "data": data,
    })



############### unit cut mmst ###################


def get_allocate_report(request):

    unit_id = request.GET.get("unit")
    line_id = request.GET.get("line")

    s_data = emp_allocate.objects.filter(
        unit=unit_id,
        line=line_id,
        date__date=date.today()
    ).values(
        "emp_code",
        "seq",
        "jobno",
        "top_bottom"
    )

    data = []

    for row in s_data:
        emp = Empwisesal.objects.using('main').filter(
            code=row["emp_code"]
        ).first()

        data.append({
            "emp_code": row["emp_code"],
            "seq": row["seq"],
            "jobno": row["jobno"],
            "top_bottom": row["top_bottom"],
            "name": emp.name if emp else ""
        })

    return JsonResponse(data, safe=False)




@api_view(['GET', 'POST'])
def get_allocate_live(request):
    unit_id = request.GET.get("unit")
    line_id = request.GET.get("line")
    selected_date = request.GET.get("date")
    selected_shift = request.GET.get("shift", "day")
    
    if selected_date:
        try:
            report_day = datetime.strptime(
                selected_date,
                "%Y-%m-%d"
            ).date()
        except ValueError:
            report_day = date.today()
    else:
        report_day = date.today()

    # --------------------------------
    # LINE
    # --------------------------------
    selected_line = Line.objects.filter(
        id=line_id
    ).only("line_number").first()

    assembly_line = (
        selected_line.line_number
        if selected_line
        else line_id
    )

    if selected_shift == "night":
        shift_start = datetime.combine(
            report_day - timedelta(days=1),
            time(20, 48)
        )
        shift_end = datetime.combine(
            report_day,
            time(8, 0)
        )
        slot_ranges = (
            (time(20, 48), time(21, 30)),
            (time(21, 30), time(22, 30)),
            (time(22, 30), time(23, 30)),
            (time(0, 0), time(1, 0)),
            (time(1, 0), time(2, 0)),
            (time(2, 0), time(3, 0)),
            (time(3, 0), time(4, 0)),
            (time(4, 0), time(5, 0)),
            (time(5, 0), time(6, 0)),
            (time(6, 0), time(7, 0)),
            (time(7, 0), time(8, 0)),
        )
    else:
        shift_start = datetime.combine(
            report_day,
            time.min
        )
        shift_end = shift_start + timedelta(days=1)
        slot_ranges = (
            (time(8, 30), time(9, 30)),
            (time(9, 30), time(10, 30)),
            (time(10, 45), time(11, 45)),
            (time(11, 45), time(12, 45)),
            (time(13, 30), time(14, 30)),
            (time(14, 30), time(15, 30)),
            (time(15, 30), time(16, 30)),
            (time(16, 30), time(17, 30)),
            (time(17, 45), time(18, 45)),
            (time(18, 45), time(20, 0)),
        )

    # --------------------------------
    # EMP ALLOCATION
    # --------------------------------
    s_data = list(emp_allocate.objects.filter(
        unit=unit_id,
        line=line_id,
        date__gte=shift_start,
        date__lt=shift_end
    ).values(
        "id",
        "emp_code",
        "machine__Identity",
        "date",
        "seq",      # E.g., "Shorts Side Pocket Attach, Shorts Pocket Dummy Stitch"
        "jobno",
        "top_bottom", # e.g. "Pant" or TBID name matching tb_name
        "status"
    ))

    # --------------------------------
    # SCANS (Included 'allocate_id' inside .values safely)
    # --------------------------------
    emp_allocation_ids = [row["id"] for row in s_data]
    
    scans = list(
        Assembly_data.objects.filter(
            unit=unit_id,
            line=assembly_line,
            date__gte=shift_start,
            date__lt=shift_end,
            allocate_id__in=emp_allocation_ids,
        ).values(
            "allocate_id",
            "machine",
            "job_no",
            "tb_name",
            "seq",
            "pc",
            "date",
            "bundle_id",
            "bdl_no",
            "size",
            "color",
            "lot",
        )
    )

    # --------------------------------
    # HELPERS
    # --------------------------------
    def normalized(value):
        return str(value or "").strip().casefold()

    def operation_key(job_no, top_bottom, process_des):
        return tuple(
            normalized(value)
            for value in (
                job_no,
                top_bottom,
                process_des
            )
        )

    def hourly_target(w_sec):
        try:
            minutes = float(w_sec or 0)

            if minutes <= 0:
                return ""

            operation_seconds = minutes * 1.15

            return int(round((60*0.75) / operation_seconds))

        except (TypeError, ValueError, ZeroDivisionError):
            return ""

    # --------------------------------
    # DEPENDENCY TARGETS & RULES FOR STOCK CALCULATION
    # --------------------------------
    job_nos_list = list(set([row["jobno"] for row in s_data]))
    
    # Fetch dependencies with wsec and process info
    dependency_rows = dependency.objects.filter(
        job_no__in=job_nos_list
    ).values("id", "job_no", "tb_name", "process_des", "wsec")

    dependency_targets = {
        operation_key(
            row["job_no"],
            row["tb_name"],
            row["process_des"]
        ): row["wsec"]
        for row in dependency_rows
    }
    
    dep_id_map = {
        operation_key(
            row["job_no"],
            row["tb_name"],
            row["process_des"]
        ): row["id"]
        for row in dependency_rows
    }

    # SAM of a job + top/bottom: sum of every operation's wsec x 1.15
    job_sam = {}
    for row in dependency_rows:
        try:
            seconds = float(row["wsec"] or 0)
        except (TypeError, ValueError):
            continue
        key = (normalized(row["job_no"]), normalized(row["tb_name"]))
        job_sam[key] = job_sam.get(key, 0) + seconds * 1.15

    # Fetch dependency data (AND/OR rules) for stock checking logic
    dep_ids = [row["id"] for row in dependency_rows]
    dep_data_qs = dependency_data.objects.filter(dep_id_id__in=dep_ids).values("dep_id_id", "and_data", "or_data", "descriptions")
    
    dep_rules = defaultdict(lambda: {"and_descs": [], "or_descs": []})
    for dd in dep_data_qs:
        if dd["and_data"]:
            dep_rules[dd["dep_id_id"]]["and_descs"].append(normalized(dd["descriptions"]))
        if dd["or_data"]:
            dep_rules[dd["dep_id_id"]]["or_descs"].append(normalized(dd["descriptions"]))

    sticker_prod_qs = TrsMcutstickerprod.objects.using('demo').filter(
        jobno__in=job_nos_list,
        livescan='1',
        scan=1
    ).values("jobno", "bundid", "tbid", "pc")

    assembly_scanned_map = set()
    for asm in Assembly_data.objects.filter(job_no__in=job_nos_list).values("job_no", "tb_name", "bundle_id", "seq"):
        if asm["seq"]:
            assembly_scanned_map.add((
                normalized(asm["job_no"]),
                normalized(asm["tb_name"]),
                normalized(asm["bundle_id"]),
                normalized(asm["seq"])
            ))

    def get_process_stock(job_no, top_bottom, process_des):
        op_key = operation_key(job_no, top_bottom, process_des)
        d_id = dep_id_map.get(op_key)
        if not d_id:
            return 0
        
        rules = dep_rules.get(d_id)
        if not rules:
            return 0
            
        and_list = rules["and_descs"]
        or_list = rules["or_descs"]
        total_and = len(and_list)
        total_or = len(or_list)

        process_total_stock = 0
        for prod in sticker_prod_qs:
            b_job = prod["jobno"]
            b_id = prod["bundid"]
            pc_val = prod["pc"] or 0
            
            matched_and = sum(1 for desc in and_list if (normalized(b_job), normalized(top_bottom), normalized(b_id), desc) in assembly_scanned_map)
            matched_or = sum(1 for desc in or_list if (normalized(b_job), normalized(top_bottom), normalized(b_id), desc) in assembly_scanned_map)

            is_and_satisfied = (total_and == matched_and)
            is_or_satisfied = (total_or == 0 or matched_or > 0)

            if not (is_and_satisfied and is_or_satisfied):
                process_total_stock += pc_val
                
        return process_total_stock
    
    emp_hourly_totals = defaultdict(
        lambda: [0] * len(slot_ranges)
    )

    # Bundles behind each hour's pieces of an allocation.
    emp_hourly_bundles = defaultdict(
        lambda: [[] for _ in slot_ranges]
    )

    for scan in scans:
        scan_datetime = scan["date"]
        if timezone.is_aware(scan_datetime):
            scan_datetime = localtime(scan_datetime)
        scan_time = scan_datetime.time().replace(
            tzinfo=None
        )
        slot_index = next(
            (
                index
                for index, (start, end)
                in enumerate(slot_ranges)
                if start <= scan_time < end
            ),
            None
        )
        if slot_index is None:
            continue

        try:
            pieces = int(scan["pc"] or 0)
        except (TypeError, ValueError):
            try:
                pieces = int(float(scan["pc"]))
            except (TypeError, ValueError):
                pieces = 0

        bundle_detail = {
            "time": scan_datetime.strftime("%I:%M %p"),
            "bundle_id": scan["bundle_id"],
            "bdl_no": scan["bdl_no"],
            "size": scan["size"],
            "color": scan["color"],
            "lot": scan["lot"],
            "process": scan["seq"],
            "pc": pieces,
        }
        alloc_id = scan.get("allocate_id")
        if alloc_id:
            emp_hourly_totals[alloc_id][slot_index] += pieces
            emp_hourly_bundles[alloc_id][slot_index].append(bundle_detail)

    # --------------------------------
    # ONLINE / OFFLINE HISTORY (emp_online_offline_data)
    # --------------------------------
    # Each slot as real datetimes, in shift order (night slots cross midnight).
    slot_datetimes = []
    for start, end in slot_ranges:
        slot_day = (
            report_day - timedelta(days=1)
            if selected_shift == "night" and start >= time(12, 0)
            else report_day
        )
        slot_start = datetime.combine(slot_day, start)
        slot_end = datetime.combine(slot_day, end)
        if slot_end <= slot_start:
            slot_end += timedelta(days=1)
        slot_datetimes.append((slot_start, slot_end))

    def plain_datetime(value):
        if value and timezone.is_aware(value):
            value = localtime(value).replace(tzinfo=None)
        return value

    status_events = defaultdict(list)  # allocate_id -> [(datetime, is_online)]
    for log in emp_online_offline_data.objects.filter(
        allocate_id__in=emp_allocation_ids,
        date__lt=shift_end,
    ).order_by("date", "id").values("allocate_id", "date", "is_online"):
        status_events[log["allocate_id"]].append(
            (plain_datetime(log["date"]), bool(log["is_online"]))
        )

    def offline_slots(events):
        """A slot is offline when the employee was offline at its start
        or went offline during it (online from the allocation)."""
        flags = []
        for slot_start, slot_end in slot_datetimes:
            online_at_start = True
            went_offline = False
            for when, is_online in events:
                if when < slot_start:
                    online_at_start = is_online
                elif when < slot_end and not is_online:
                    went_offline = True
            flags.append(not online_at_start or went_offline)
        return flags

    # Online time: from the allocation to now (or the end of the last slot), less the
    # time offline. Moving an employee to another allocation takes the old one offline
    # without a history row, so the next allocation of the employee also ends it.
    report_end = min(datetime.now(), slot_datetimes[-1][1])
    later_allocations = defaultdict(list)  # emp_code -> [(date, id)]
    for other in emp_allocate.objects.filter(
        emp_code__in={row["emp_code"] for row in s_data},
        date__gte=shift_start,
        date__lt=shift_end,
    ).values("id", "emp_code", "date"):
        later_allocations[str(other["emp_code"]).strip()].append(
            (plain_datetime(other["date"]), other["id"])
        )

    def to_minute(value):
        # Whole minutes, as the report shows them (09:04:57 counts as 09:04)
        return value.replace(second=0, microsecond=0)

    def online_minutes(row, events):
        start = plain_datetime(row["date"])
        if not start or start >= report_end:
            return 0
        start = to_minute(start)
        end = to_minute(report_end)
        events = [(to_minute(when), is_online) for when, is_online in events]
        if not row["status"]:
            moved_at = [
                when for when, other_id in later_allocations.get(str(row["emp_code"]).strip(), [])
                if other_id != row["id"] and when > start
            ]
            if moved_at:
                end = min(end, to_minute(min(moved_at)))
        total = timedelta(0)
        online_since = start
        for when, is_online in events:
            if when >= end:
                break
            if when <= start:
                online_since = start if is_online else None
                continue
            if is_online and online_since is None:
                online_since = when
            elif not is_online and online_since is not None:
                total += when - online_since
                online_since = None
        if online_since is not None and end > online_since:
            total += end - online_since
        return int(total.total_seconds() // 60)

    data = []

    for row in s_data:
        emp = Empwisesal.objects.using(
            "main"
        ).filter(
            code=row["emp_code"]
        ).first()

        if emp and emp.name:
            employee_name = emp.name
        else:
            contractor_emp = Cont_employee.objects.filter(
                code=row["emp_code"]
            ).first()

            employee_name = (
                contractor_emp.name
                if contractor_emp
                else ""
            )

        # Only this allocation's own scans. (A machine + job + top/bottom fallback
        # gave an allocation the pieces of another allocation on the same machine.)
        employee_hours = emp_hourly_totals.get(row["id"]) or [0] * len(slot_ranges)
        employee_bundles = emp_hourly_bundles.get(row["id"]) or [[] for _ in slot_ranges]

        allocation_datetime = row["date"]
        if timezone.is_aware(allocation_datetime):
            allocation_datetime = localtime(allocation_datetime)

        allocation_time = (
            allocation_datetime
            .time()
            .replace(tzinfo=None)
        )

        allocation_slot = next(
            (
                index + 1
                for index, (start, end)
                in enumerate(slot_ranges)
                if start <= allocation_time < end
            ),
            1
        )

        allocation_time_display = allocation_datetime.strftime("%I:%M %p")
        seq_str = row["seq"] or ""
        individual_seqs = [s.strip() for s in seq_str.split(",") if s.strip()]
        
        total_target = 0
        total_stock_sum = 0
        sam_time = []

        for s in individual_seqs:
            op_k = operation_key(row["jobno"], row["top_bottom"], s)

            t_val = dependency_targets.get(op_k, "")
            
            sam_time.append({
                "seq": s,
                "w_sec": t_val
            })
            if t_val:
                parsed_t = hourly_target(t_val)
                if isinstance(parsed_t, int):
                    total_target += parsed_t
            
            total_stock_sum += get_process_stock(row["jobno"], row["top_bottom"], s)

        data.append({
            "emp_code": row["emp_code"],
            "machine": row["machine__Identity"],
            "status": row["status"],
            "seq": row["seq"], 
            "jobno": row["jobno"],
            "top_bottom": row["top_bottom"],
            "name": employee_name,
            "allocation_slot": allocation_slot,
            "allocation_time": allocation_time_display,
            "target": total_target if total_target > 0 else "",
            "total_stock": total_stock_sum,
            "hours": employee_hours,
            "hour_bundles": employee_bundles,
            "sam_time": sam_time,
            "job_sam": round(job_sam.get((normalized(row["jobno"]), normalized(row["top_bottom"])), 0), 2),
            "allocate_id": row["id"],
            "offline_slots": offline_slots(status_events.get(row["id"], [])),
            "online_minutes": online_minutes(row, status_events.get(row["id"], [])),
            "status_log": [
                {
                    "status": "Online" if is_online else "Offline",
                    "time": when.strftime("%d-%m-%Y %I:%M %p"),
                }
                for when, is_online in status_events.get(row["id"], [])
            ],
        })

    return JsonResponse(
        data,
        safe=False
    )



def get_completed_bundles(request):
    """Bundles whose every assembly process (dependency trn = 'A') is scanned,
    with the last of those scans in the unit during the selected shift.
    Each bundle reports the pieces of that last process scan."""
    unit_id = request.GET.get("unit")
    selected_date = request.GET.get("date")
    selected_shift = request.GET.get("shift", "day")

    if not unit_id:
        return JsonResponse({"error": "unit is required"}, status=400)
    try:
        unit_number = int(unit_id)
    except (TypeError, ValueError):
        return JsonResponse({"error": "unit must be a number"}, status=400)

    try:
        report_day = datetime.strptime(selected_date or "", "%Y-%m-%d").date()
    except ValueError:
        report_day = date.today()

    # Same shift windows as get_allocate_live.
    if selected_shift == "night":
        shift_start = datetime.combine(report_day - timedelta(days=1), time(20, 48))
        shift_end = datetime.combine(report_day, time(8, 0))
    else:
        shift_start = datetime.combine(report_day, time.min)
        shift_end = shift_start + timedelta(days=1)

    def normalized(value):
        return str(value or "").strip().casefold()

    def to_pieces(value):
        try:
            return int(float(value or 0))
        except (TypeError, ValueError):
            return 0

    def plain_time(value):
        if value and timezone.is_aware(value):
            value = localtime(value).replace(tzinfo=None)
        return value

    # Jobs scanned in this unit during the shift: only they can finish a bundle here.
    job_nos = list(
        Assembly_data.objects.filter(
            unit=unit_number,
            date__gte=shift_start,
            date__lt=shift_end,
        ).values_list("job_no", flat=True).distinct()
    )
    if not job_nos:
        return JsonResponse([], safe=False)

    # Assembly processes of each job + top/bottom.
    required = defaultdict(dict)  # (job, tb) -> {normalized process: process name}
    for row in dependency.objects.filter(job_no__in=job_nos, trn="A").values(
        "job_no", "tb_name", "process_des"
    ):
        process = normalized(row["process_des"])
        if process:
            required[(normalized(row["job_no"]), normalized(row["tb_name"]))][process] = (
                str(row["process_des"] or "").strip()
            )

    # First scan of each process of each bundle (any unit, any day).
    first_scans = defaultdict(dict)  # (job, tb, bundle) -> {process: row}
    for row in Assembly_data.objects.filter(job_no__in=job_nos).values(
        "unit", "line", "job_no", "tb_name", "machine", "seq", "date",
        "bundle_id", "bdl_no", "size", "color", "lot", "pc", "emp_id",
    ).order_by("date", "id"):
        job_tb = (normalized(row["job_no"]), normalized(row["tb_name"]))
        process = normalized(row["seq"])
        if process not in required.get(job_tb, {}):
            continue
        scans = first_scans[job_tb + (normalized(row["bundle_id"]),)]
        scans.setdefault(process, row)

    data = []
    for (job, tb, _bundle), scans in first_scans.items():
        processes = required[(job, tb)]
        if len(scans) < len(processes):
            continue  # some assembly process is still pending
        last = max(scans.values(), key=lambda row: plain_time(row["date"]))
        finished_at = plain_time(last["date"])
        if not (shift_start <= finished_at < shift_end) or last["unit"] != unit_number:
            continue
        data.append({
            "job_no": str(last["job_no"] or "").strip(),
            "top_bottom": str(last["tb_name"] or "").strip(),
            "bundle_id": last["bundle_id"],
            "bdl_no": last["bdl_no"],
            "size": last["size"],
            "color": last["color"],
            "lot": last["lot"],
            "line": last["line"],
            "machine": last["machine"],
            "emp_id": last["emp_id"],
            "last_process": processes[normalized(last["seq"])],
            "process_count": len(processes),
            "pc": to_pieces(last["pc"]),
            "completed_at": finished_at.strftime("%d-%m-%Y %I:%M %p"),
            "completed_iso": finished_at.isoformat(),
        })

    data.sort(key=lambda row: (row["job_no"], row["top_bottom"], row["completed_iso"]))
    return JsonResponse(data, safe=False)


def machine_allocation_api(request):
    selected_date = request.GET.get("date")
    unit_id = request.GET.get("unit")

    if selected_date:
        try:
            selected_date = datetime.strptime(selected_date, "%Y-%m-%d").date()
        except:
            selected_date = date.today()
    else:
        selected_date = date.today()

    # ------------------------------------
    # Machine Allocation
    # ------------------------------------

    allocations = MachineAllocation.objects.select_related(
        "machine",
        "unit",
        "line"
    ).order_by("-allocated_at", "-id")

    # Keep only latest allocation for each machine
    latest_allocations = []
    seen = set()

    for allocation in allocations:
        if allocation.machine_id in seen:
            continue

        seen.add(allocation.machine_id)
        latest_allocations.append(allocation)

    # Apply Unit Filter AFTER removing duplicates
    if unit_id:
        latest_allocations = [
            x for x in latest_allocations
            if str(x.unit_id) == str(unit_id)
        ]

    result = []

    total_machine = len(latest_allocations)
    online_machine = 0
    idle_machine = 0

    for allocation in latest_allocations:

        emp_queryset = emp_allocate.objects.filter(
            machine_id=allocation.machine_id,
            date__date=selected_date
        )

        if unit_id:
            emp_queryset = emp_queryset.filter(unit=unit_id)

        employees = list(
            emp_queryset.values(
                "emp_code",
                "date",
                "unit",
                "machine_id",
                "line",
                "status",
                "seq",
                "jobno",
                "top_bottom"
            ).distinct()
        )

        machine_status = "online" if employees else "idle"

        if machine_status == "online":
            online_machine += 1
        else:
            idle_machine += 1

        result.append({
            "machine": {
                "id": allocation.machine.id,
                "identity": allocation.machine.Identity,
                "item": allocation.machine.Item,
                "description": allocation.machine.Description,
                "mcgrp": allocation.machine.mcgrp,
                "status": machine_status,
            },

            "allocation": {
                "unit_id": allocation.unit.id if allocation.unit else None,
                "unit_name": allocation.unit.name if allocation.unit else None,
                "line_id": allocation.line.id if allocation.line else None,
                "line_number": allocation.line.line_number if allocation.line else None,
                "machine_id": allocation.machine.id,
                "allocated_at": allocation.allocated_at.strftime("%Y-%m-%d %H:%M:%S")
                if allocation.allocated_at else None,
            },
            "employee_count": len(employees),
            "employees": employees,
        })

    return JsonResponse({
        "status": True,
        "selected_date": selected_date.strftime("%Y-%m-%d"),
        "selected_unit": unit_id,
        "total_machine": total_machine,
        "online_machine": online_machine,
        "idle_machine": idle_machine,
        "count": len(result),
        "data": result,
    })

def machine_attendance_api(request):
    try:
        with connections['demo'].cursor() as cursor:
            cursor.execute("EXEC pr_Tailor_PresentAbsent")
            columns = [col[0] for col in cursor.description]
            rows = cursor.fetchall()

        data = []

        for row in rows:
            row_dict = dict(zip(columns, row))

            data.append({
                "detp": row_dict.get("detp"),
                "code": row_dict.get("code"),
                "name": row_dict.get("name"),
                "status": row_dict.get("stat")
            })

        return JsonResponse(data, safe=False)

    except Exception as e:
        return JsonResponse({
            "status": False,
            "error": str(e)
        })



def machine_attendance_api(request):
    try:
        with connections['demo'].cursor() as cursor:

            # Check which database Django is connected to
            cursor.execute("SELECT DB_NAME()")
            db_name = cursor.fetchone()[0]
            print("Database :", db_name)

            # Execute Stored Procedure
            cursor.execute("EXEC pr_Tailor_PresentAbsent")

            # Get column names
            columns = [col[0] for col in cursor.description]
            print("Columns :", columns)

            # Fetch all rows
            rows = cursor.fetchall()

            if rows:
                print("First Row :", rows[0])

                first_row_dict = dict(zip(columns, rows[0]))
                print("First Row Dict :", first_row_dict)

            data = []

            for row in rows:
                row_dict = dict(zip(columns, row))

                data.append({
                    "dept": row_dict.get("dept"),
                    "code": row_dict.get("code"),
                    "name": row_dict.get("name"),
                    "status": row_dict.get("stat")
                })

        return JsonResponse({
            "status": True,
            "database": db_name,
            "data": data
        })

    except Exception as e:
        return JsonResponse({
            "status": False,
            "error": str(e)
        })



def needle_report_api(request):
    if request.method == "GET":
        today = datetime.now(ZoneInfo("Asia/Kolkata")).date()

        data = (
            Needle_change.objects.using("default")
            .filter(date__date=today)
            .values()
        )

        return JsonResponse(list(data), safe=False)

    return JsonResponse({"error": "Only GET method is allowed"}, status=405)
    

def get_shift(dt):
    if dt is None:
        return "NOT CHECK"

    # The project stores Django DateTimeField values as naive datetimes
    # when USE_TZ=False, so only call localtime() for aware datetimes.
    if timezone.is_aware(dt):
        dt = timezone.localtime(dt)

    t = dt.time()

    # Contiguous boundaries ensure no records fall into "NOT CHECK" during break times
    if time(0, 0) <= t < time(10, 45):
        return "I"
    elif time(10, 45) <= t < time(13, 30):
        return "II"
    elif time(13, 30) <= t < time(15, 30):
        return "III"
    elif time(15, 30) <= t < time(17, 45):
        return "IV"
    elif time(17, 45) <= t < time(20, 45):
        return "V"
    else:
        return "VI"

def qcroving(request):
    unit = request.GET.get("unit")
    date = request.GET.get("date")

    qc_queryset = qc_piece_data.objects.all()

    if unit:
        qc_queryset = qc_queryset.filter(unit=unit)

    # Date Filter
    if date:
        qc_queryset = qc_queryset.filter(date__date=date)
    else:
        qc_queryset = qc_queryset.filter(date__date=timezone.now().date())

    def normalized_key(*values):
        return tuple(str(value or "").strip().casefold() for value in values)

    # 1. Summary Query
    qc_list = list(
        qc_queryset.values(
            "machine_id",
            "bundle_id",
            "jobno",
            "product",
            "seq",
            "size",
        ).annotate(
            mistake_count=Sum("mistake_count"),
            max_date=Max("date"),
            total_pieces=Max("total_pieces"),
            checked_piece=Max("piece_no"),
            qc_line=Max("line")
        )
    )

    # --- OPTIMIZATION START ---
    # Extract only the IDs present in today's active QC data
    active_machine_ids = set(r["machine_id"] for r in qc_list if r.get("machine_id"))
    active_bundle_ids = set(r["bundle_id"] for r in qc_list if r.get("bundle_id"))
    # --- OPTIMIZATION END ---

    # 2. Mistake Details
    piece_map = {}
    piece_queryset = (
        qc_queryset
        .exclude(category="no_mistake")
        .exclude(mistake_count=0)
        .values("machine_id", "bundle_id", "jobno", "seq", "size", "piece_no", "mistake_name")
        .order_by("piece_no")
    )

    for p in piece_queryset:
        key = normalized_key(p["bundle_id"], p["machine_id"], p["jobno"], p["seq"], p["size"])
        piece_map.setdefault(key, []).append({
            "piece_no": p["piece_no"],
            "mistake_name": p["mistake_name"],
        })

    # 3. Machine Map - OPTIMIZED (Only fetch relevant machines)
    machines = {
        m.Identity: m 
        for m in machine_details.objects.filter(Identity__in=active_machine_ids)
    }

    # 4. Employee Map - OPTIMIZED (Only fetch relevant employees)
    emp_map = {}
    emp_queryset = emp_allocate.objects.select_related("machine").filter(machine__Identity__in=active_machine_ids)
    
    if unit:
        emp_queryset = emp_queryset.filter(unit=unit)

    for e in emp_queryset.order_by("-date"):
        if e.machine and e.machine.Identity:
            if e.machine.Identity not in emp_map:
                emp_map[e.machine.Identity] = e

    # 5. Final QC Data - OPTIMIZED (Only fetch relevant bundles)
    final_queryset = qc_piece_final.objects.using("default").filter(bundle_id__in=active_bundle_ids)

    if unit:
        final_queryset = final_queryset.filter(unit=unit)

    if date:
        final_queryset = final_queryset.filter(date__date=date)
    else:
        final_queryset = final_queryset.filter(date__date=timezone.now().date())

    final_map = {}
    for f in final_queryset:
        key = normalized_key(f.bundle_id, f.machine_id, f.jobno, f.seq, f.size)
        final_map[key] = {
            "total_pieces": f.total_pieces,
            "checked_piece": f.checked_piece,
            "line": f.line, 
        }

    # 6. Result Assembly
    result = []
    for row in qc_list:
        machine = machines.get(row["machine_id"])
        emp = emp_map.get(row["machine_id"])

        if unit and emp is None:
            continue

        timeline = get_shift(row["max_date"])
        key = normalized_key(row["bundle_id"], row["machine_id"], row["jobno"], row["seq"], row["size"])

        final_data = final_map.get(
            key,
            {
                "total_pieces": row["total_pieces"] or 0,
                "checked_piece": row["checked_piece"] or 0,
                "line": row["qc_line"],
            },
        )

        mistakes = piece_map.get(key, [])
        m_count = row["mistake_count"] or 0

        if m_count == 0:
            status = "Perfect"
        elif m_count <= 2:
            status = "Good"
        else:
            status = "Priority"

        result.append({
            "machine_pk": machine.id if machine else None,
            "identity": machine.Identity if machine else None,
            "emp_code": emp.emp_code if emp else None,
            "unit": emp.unit if emp else None,
            "line": final_data["line"], 
            "date": row["max_date"].strftime("%d/%m/%Y %H:%M:%S") if row["max_date"] else None,
            "timeline": timeline,
            "jobno": row["jobno"],
            "product": row["product"],
            "size": row["size"],
            "seq": row["seq"],
            "bundle_id": row["bundle_id"],
            "total_pieces": final_data["total_pieces"],
            "checked_piece": final_data["checked_piece"],
            "mistake_count": m_count,
            "status": status,
            "mistakes": mistakes,
        })

    return JsonResponse(result, safe=False)

SHIFT_WINDOWS = {
    "I":   (time(8, 30),  time(10, 30)),
    "II":  (time(10, 45), time(12, 45)),
    "III": (time(13, 30), time(15, 30)),
    "IV":  (time(15, 30), time(17, 30)),
    "V":   (time(17, 45), time(20, 0)),
    "VI":  (time(20, 45), time(23, 30)),
}

SHIFT_ALLOWANCE = timedelta(minutes=5)


def get_shift_with_allowance(row_datetime):
    if row_datetime is None:
        return None

    if timezone.is_aware(row_datetime):
        row_datetime = timezone.localtime(row_datetime)

    ref_date = row_datetime.date()
    current_dt = datetime.combine(ref_date, row_datetime.time())

    # Pass 1: exact (unbuffered) window match — shifts never overlap here,
    # even when back-to-back like III (ends 15:30) / IV (starts 15:30)
    for shift_name, (start, end) in SHIFT_WINDOWS.items():
        start_dt = datetime.combine(ref_date, start)
        end_dt = datetime.combine(ref_date, end)

        if start_dt <= current_dt <= end_dt:
            return shift_name

    # Pass 2: outside every real window — apply the 5-min allowance,
    # picking the closest shift if more than one buffer reaches this time
    best_shift = None
    best_distance = None

    for shift_name, (start, end) in SHIFT_WINDOWS.items():
        start_dt = datetime.combine(ref_date, start)
        end_dt = datetime.combine(ref_date, end)

        if current_dt < start_dt:
            distance = start_dt - current_dt
        else:
            distance = current_dt - end_dt

        if distance <= SHIFT_ALLOWANCE and (best_distance is None or distance < best_distance):
            best_distance = distance
            best_shift = shift_name

    return best_shift


def qc_roving_summary(request):

    date = request.GET.get("date")
    requested_timeline = request.GET.get("timeline")

    if date:
        selected_date = date
    else:
        selected_date = timezone.now().date()

    today = timezone.now().date()

    ALL_SHIFTS = ["I", "II", "III", "IV", "V", "VI"]

    if requested_timeline:
        if requested_timeline not in ALL_SHIFTS:
            return JsonResponse(
                {"error": f"Invalid timeline '{requested_timeline}'. Must be one of {ALL_SHIFTS}"},
                status=400
            )
        shifts = [requested_timeline]
    else:
        shifts = ALL_SHIFTS

    # ---------------------------------------
    # Line.id -> line_number lookup
    # ---------------------------------------
    line_number_lookup = dict(Line.objects.values_list("id", "line_number"))

    # ---------------------------------------
    # Today's Machine Assignment (emp_allocate)
    # ---------------------------------------
    emp_allocations = (
        emp_allocate.objects
        .filter(date__date=today)
        .select_related("machine")
        .order_by("-date", "-id")
    )

    machine_unit_line_map = {}
    unit_line_machine = defaultdict(set)
    seen_machines = set()

    for emp in emp_allocations:
        if not emp.machine_id:
            continue

        identity = emp.machine.Identity

        if identity in seen_machines:
            continue

        seen_machines.add(identity)

        unit = emp.unit
        line_number = line_number_lookup.get(emp.line)

        if line_number is None:
            continue

        machine_unit_line_map[identity] = (unit, line_number)
        unit_line_machine[(unit, line_number)].add(identity)

    # ---------------------------------------
    # QC Summary
    # ---------------------------------------
    qc_queryset = (
        qc_piece_data.objects
        .filter(date__date=selected_date)
    )

    qc_summary = (
        qc_queryset
        .values("machine_id", "line", "date")
        .annotate(
            mistake_count=Sum("mistake_count")
        )
    )

    # ---------------------------------------
    # Machine Status
    # ---------------------------------------
    machine_status = {}

    for row in qc_summary:

        machine = row["machine_id"]

        mapping = machine_unit_line_map.get(machine)

        if not mapping:
            continue

        unit, mapped_line = mapping

        shift = get_shift_with_allowance(row["date"])

        if shift is None:
            continue

        if requested_timeline and shift != requested_timeline:
            continue

        mistake = row["mistake_count"] or 0

        if mistake == 0:
            status = "Perfect"
        elif mistake <= 2:
            status = "Good"
        else:
            status = "Priority"

        machine_status[(unit, shift, machine)] = status

    # ---------------------------------------
    # Final Summary
    # ---------------------------------------
    result = []

    for (unit, line_number), machines in unit_line_machine.items():

        total_machine = len(machines)

        for shift in shifts:

            priority = 0
            good = 0
            perfect = 0

            checked = set()

            for machine in machines:

                status = machine_status.get((unit, shift, machine))

                if not status:
                    continue

                checked.add(machine)

                if status == "Priority":
                    priority += 1
                elif status == "Good":
                    good += 1
                elif status == "Perfect":
                    perfect += 1

            not_check = total_machine - len(checked)
            checked_count = len(checked)

            result.append({
                "unit": unit,
                "line": line_number,
                "timeline": shift,
                "assigned_machine": total_machine,
                "checked_machine": checked_count,
                "priority": priority,
                "good": good,
                "perfect": perfect,
                "not_check": not_check
            })

    return JsonResponse(result, safe=False)


def get_sign_display(sign_field):
    """Helper to safely read either an image URL or a plain text string."""
    if not sign_field:
        return None
    # If the database contains the exact text "Verify"
    if str(sign_field) == "Verify":
        return "Verify"
    # Otherwise, if it's a file/image, get its URL safely
    if hasattr(sign_field, 'url'):
        try:
            return sign_field.url
        except ValueError:
            return None
    return str(sign_field)

def role_qc(request):
    roles = list(VueUloginRole.objects.values())

    return JsonResponse({
        "status": True,
        "message": "Roles fetched successfully",
        "count": len(roles),
        "data": roles
    })


        
@csrf_exempt
def qc_hourly_signature(request):
    if request.method == "GET":
        unit = request.GET.get("unit")
        line = request.GET.get("line")
        approval_hour = request.GET.get("hour")
        report_date = request.GET.get("date") or str(date.today())

        filters = {"date": report_date}
        if unit: filters["unit"] = unit
        if line: filters["line"] = line
        if approval_hour: filters["approval_hour"] = approval_hour

        approvals = qc_hourly_approval.objects.filter(**filters).order_by("approval_hour")
        data = []

        for row in approvals:
            data.append({
                "id": row.id,
                "unit": row.unit,
                "hour": row.approval_hour,
                "date": str(row.date),
                "unit_incharge": {
                    "user": row.unit_incharge_user,
                    # USE HELPER FUNCTION HERE SO IT DOESN'T CRASH ON .url
                    "sign": get_sign_display(row.unit_incharge_sign),
                    "time": row.unit_incharge_time.strftime('%I:%M %p') if row.unit_incharge_time else None,
                },
                "oa": {
                    "user": row.oa_user,
                    "sign": get_sign_display(row.oa_sign),
                    "time": row.oa_time.strftime('%I:%M %p') if row.oa_time else None,
                },
                "fm": {
                    "user": row.fm_user,
                    "sign": get_sign_display(row.fm_sign),
                    "time": row.fm_time.strftime('%I:%M %p') if row.fm_time else None,
                }
            })
        return JsonResponse(data, safe=False)

    elif request.method == "POST":
        body = json.loads(request.body)
        unit = body.get("unit")
        line = body.get("line", "")
        approval_hour_raw = body.get("hour") if body.get("hour") is not None else body.get("approval_hour")
        role = body.get("role")
        user = body.get("user")
        sign_payload = body.get("signature") 
        raw_date = body.get("date")

        if approval_hour_raw in (None, "", "null", "None"):
            approval_hour = 1
        else:
            try:
                approval_hour = int(approval_hour_raw)
            except (TypeError, ValueError):
                return JsonResponse({"status": False, "message": "Invalid approval hour"}, status=400)

        if not 1 <= approval_hour <= 6:
            return JsonResponse({"status": False, "message": "approval hour must be between 1 and 6"}, status=400)

        report_date = parse_date(raw_date) if raw_date else date.today()

        obj, created = qc_hourly_approval.objects.get_or_create(
            unit=unit, line=line, approval_hour=approval_hour, date=report_date
        )

        now = timezone.now()
        
        # Determine what to save (decode base64 if it's an image, otherwise use the plain text string)
        final_sign_value = None
        if sign_payload:
            if ';base64,' in sign_payload:
                format, imgstr = sign_payload.split(';base64,')
                ext = format.split('/')[-1]
                file_name = f"{unit}_{approval_hour}_{role}_{now.timestamp()}.{ext}"
                final_sign_value = ContentFile(base64.b64decode(imgstr), name=file_name)
            else:
                final_sign_value = sign_payload  # Simply save "Verify"

        if role == "UNIT":
            obj.unit_incharge_user = user
            if final_sign_value: obj.unit_incharge_sign = final_sign_value
            obj.unit_incharge_time = now
        elif role == "OA":
            obj.oa_user = user
            if final_sign_value: obj.oa_sign = final_sign_value
            obj.oa_time = now
        elif role == "FM":
            obj.fm_user = user
            if final_sign_value: obj.fm_sign = final_sign_value
            obj.fm_time = now
        else:
            return JsonResponse({"status": False, "message": "Invalid Role"}, status=400)

        obj.save()
        return JsonResponse({"status": True, "message": "Signature Saved", "id": obj.id})


def qc_hourly_approval_api(request):

    data = QcHourlyApproval.objects.all()

    datas=list(data.values())
    return JsonResponse(datas, safe=False)  


############################################### MMST ASSIGN #####################################################


def get_cutting_measurements(request):
    sl = request.GET.get('sl')

    if not sl:
        return JsonResponse({
            "status": "error",
            "message": "sl is required",
            "data": []
        }, status=400)

    with connections['demo'].cursor() as cursor:
        cursor.execute(
            """
            EXEC sp_GetStickerDetails_BySL
                @sl=%s
            """,
            [sl]
        )

        columns = [col[0] for col in cursor.description]
        rows = cursor.fetchall()

    result = [
        dict(zip(columns, row))
        for row in rows
    ]

    jobno = None
    top_bottom = None
    plan_no = None

    for row in result:
        if row.get("jobno"):
            jobno = str(row.get("jobno")).strip()
        if row.get("TopBottom_des"):
            top_bottom = str(row.get("TopBottom_des")).strip()
        for plan_key in (
            "plan_no", "planNo", "Planno", "PlanNo", "planno", "PLAN_NO", "plan"
        ):
            if row.get(plan_key):
                plan_no = str(row.get(plan_key)).strip()
                break
        if jobno and top_bottom and plan_no:
            break

    def entry_number_key(entry_no):
        try:
            set_no, item_no = str(entry_no).split("-", 1)
            return int(set_no), int(item_no)
        except (TypeError, ValueError):
            return float("inf"), float("inf")

    saved_entry_map = {}
    skipped_entry_map = {}
    measurement_order_map = {}
    all_saved_entries = []
    saved_measurements = []
    master_status = False

    if jobno and top_bottom:
        master = MeasurementMas.objects.filter(
            jobno=jobno,
            bundle_no=str(sl).strip(),
            plan_no=plan_no or "",
        ).first()

        if master:
            master_status = bool(master.status)
            saved_measurements = list(
                master.measurements.values(
                    "mes_id",
                    "mesurement_name",
                    "d_type",
                    "standard",
                    "tol",
                    "group",
                    "input_value",
                )
            )

        saved_entries = MeasurementEntry.objects.filter(
            order_no=jobno,
            top_bottom=top_bottom,
        ).order_by("id")

        if not saved_entries.exists():
            return JsonResponse({
                "status": "error",
                "message": "Please create your Measurement Flow Assign",
                "data": []
            }, status=400)

        for entry in saved_entries:
            key = str(entry.measurement or "").strip().lower()
            field_key = (
                f"{str(entry.group).strip().lower()}_"
                f"{str(entry.d_type).strip().lower()}"
                if str(entry.d_type).strip().upper() != "STD"
                else str(entry.group).strip().lower()
            )

            if entry.mes_order:
                measurement_order_map[key] = min(
                    measurement_order_map.get(key, entry.mes_order),
                    entry.mes_order,
                )

            if entry.skip_mes or str(entry.entry_no).strip() == "0":
                skipped_entry_map.setdefault(key, set()).add(field_key)
                continue

            entry_data = {
                "entry_no": entry.entry_no,
                "group": entry.group,
                "d_type": entry.d_type,
                "mes_order": entry.mes_order,
            }
            all_saved_entries.append(entry_data)
            if not key:
                continue
            saved_entry_map.setdefault(key, []).append(entry_data)

    all_saved_entries.sort(key=lambda item: entry_number_key(item["entry_no"]))
    all_entry_numbers = [
        item["entry_no"] for item in all_saved_entries
    ]

    for row in result:
        measurdtls = str(row.get("measurdtls") or "").strip()
        base_key = measurdtls.lower()

        matched_entries = saved_entry_map.get(base_key, [])

        if not matched_entries:
            normalized = base_key.replace("-", " ").replace("_", " ")
            for key, entries in saved_entry_map.items():
                if normalized in key or key in normalized:
                    matched_entries = entries
                    break

        matched_entries = sorted(
            matched_entries,
            key=lambda item: entry_number_key(item["entry_no"]),
        )

        row["saved_entry_numbers"] = matched_entries
        row["skip_fields"] = sorted(
            skipped_entry_map.get(base_key, set())
        )
        row["mes_order"] = measurement_order_map.get(base_key, 0)
        row["entry_no_sequence"] = [
            item["entry_no"] for item in matched_entries
        ]
        row["all_entry_no_sequence"] = all_entry_numbers
        row["entry_no"] = (
            matched_entries[0]["entry_no"]
            if matched_entries else ""
        )

    result.sort(
        key=lambda row: (
            row.get("mes_order") or float("inf"),
            str(row.get("measurdtls") or "").lower(),
        )
    )

    return JsonResponse({
        "status": "success",
        "plan_no": plan_no or "",
        "master_status": master_status,
        "saved_measurements": saved_measurements,
        "data": result
    })



# ============================================================
# 1. ORDER LIST
# ============================================================

@require_GET
def get_mmst_orders(request):

    try:

        data = list(
            MmstAssign.objects.using("demo")
            .filter(
                ordno__isnull=False
            )
            .values("ordno")
            .distinct()
            .order_by("ordno")
        )

        return JsonResponse({
            "success": True,
            "data": data
        })

    except Exception as e:

        print("get_mmst_orders error:", e)

        return JsonResponse({
            "success": False,
            "message": str(e),
            "data": []
        }, status=500)


# ============================================================
# 2. TOP / BOTTOM
# ============================================================

@require_GET
def get_mmst_topbottom(request):

    ordno = request.GET.get("ordno")
    print("Received ordno:", ordno)  # Debugging line

    if not ordno:
        return JsonResponse({
            "success": False,
            "message": "ordno is required",
            "data": []
        }, status=400)

    try:

        data = list(
            MmstAssign.objects.using("demo")
            .filter(
                ordno=ordno,
                tbid__isnull=False
            )
            .values(
                "tbid",
                "topbottom_des"
            )
            .distinct()
            .order_by("topbottom_des")
        )

        return JsonResponse({
            "success": True,
            "data": data
        })

    except Exception as e:

        print("get_mmst_topbottom error:", e)

        return JsonResponse({
            "success": False,
            "message": str(e),
            "data": []
        }, status=500)


# ============================================================
# 3. TYPE
# ============================================================

@require_GET
def get_mmst_types(request):

    ordno = request.GET.get("ordno")
    tbid = request.GET.get("tbid")

    if not ordno or not tbid:

        return JsonResponse({
            "success": False,
            "message": "ordno and tbid are required",
            "data": []
        }, status=400)

    try:

        data = list(
            MmstAssign.objects.using("demo")
            .filter(
                ordno=ordno,
                tbid=tbid,
                ty__isnull=False
            )
            .exclude(
                ty=""
            )
            .values(
                "ty"
            )
            .distinct()
            .order_by("ty")
        )

        top_bottoms = dict(
            MmstAssign.objects.using("demo")
            .filter(
                ordno=ordno,
                tbid=tbid,
                ty__isnull=False,
            )
            .exclude(ty="")
            .values_list("ty", "topbottom_des")
            .distinct()
        )

        for item in data:
            top_bottom = top_bottoms.get(item["ty"], "")
            item["entry_exists"] = MeasurementEntry.objects.filter(
                order_no=ordno,
                top_bottom=top_bottom,
                type=item["ty"],
            ).exists()

        return JsonResponse({
            "success": True,
            "data": data
        })

    except Exception as e:

        print("get_mmst_types error:", e)

        return JsonResponse({
            "success": False,
            "message": str(e),
            "data": []
        }, status=500)


# ============================================================
# 4. MEASUREMENTS
# ============================================================

@require_GET
def get_mmst_measurements(request):

    ordno = request.GET.get("ordno")
    tbid = request.GET.get("tbid")
    ty = request.GET.get("ty")

    if not ordno:
        return JsonResponse({
            "success": False,
            "message": "ordno is required",
            "data": []
        }, status=400)

    if not tbid:
        return JsonResponse({
            "success": False,
            "message": "tbid is required",
            "data": []
        }, status=400)

    if not ty:
        return JsonResponse({
            "success": False,
            "message": "ty is required",
            "data": []
        }, status=400)

    try:

        data = list(
            MmstAssign.objects.using("demo")
            .using("demo")
            .filter(
                ordno=ordno,
                tbid=tbid,
                ty=ty
            )
            .values(
                "measurdtls"
            )
            .distinct()
            .order_by("measurdtls")
        )

        return JsonResponse({
            "success": True,
            "data": data
        })

    except Exception as e:

        print(
            "get_mmst_measurements error:",
            e
        )

        return JsonResponse({
            "success": False,
            "message": str(e),
            "data": []
        }, status=500)



@csrf_exempt
def measuremententry_save(request):

    if request.method != "POST":
        return JsonResponse(
            {
                "success": False,
                "message": "POST method required"
            },
            status=405
        )

    try:
        data = json.loads(request.body)

        if isinstance(data, dict) and isinstance(data.get("measurements"), list):
            payloads = data["measurements"]
        elif isinstance(data, list):
            payloads = data
        else:
            payloads = [data]

        if not payloads:
            return JsonResponse({
                "success": False,
                "message": "No measurable entries found to save."
            }, status=400)

        created_entries = []
        errors = []

        for idx, payload in enumerate(payloads):
            try:
                mes_id = payload.get("mes_id")

                order_no = str(payload.get("ordno", "")).strip()
                top_bottom = str(payload.get("tob_bottom", "")).strip()
                measurement = str(payload.get("mesurement_name", "")).strip()
                measurement_type = str(payload.get("ty", "")).strip()
                input_value = payload.get("input_value")
                mes_order = payload.get("mes_order", 0)
                skip_mes = payload.get("skip_mes", False)
                if isinstance(skip_mes, str):
                    skip_mes = skip_mes.strip().lower() in {
                        "1", "true", "yes", "on"
                    }
                else:
                    skip_mes = bool(skip_mes)

                try:
                    mes_order = int(mes_order or 0)
                except (TypeError, ValueError):
                    mes_order = 0

                group = str(payload.get("group", "")).strip().upper()
                d_type = str(payload.get("d_type", "STD")).strip().upper()
                entry_no = str(payload.get("entry_no", "")).strip()
                jobno = str(payload.get("jobno", "")).strip()
                size = str(payload.get("size", "")).strip()
                pcs = payload.get("pcs")
                standard = payload.get("standard")
                tolerance = payload.get("tol")

                if not order_no:
                    raise ValueError(f"Entry {idx + 1}: Order No is required")

                if not top_bottom:
                    raise ValueError(f"Entry {idx + 1}: Top / Bottom is required")

                if not measurement:
                    raise ValueError(f"Entry {idx + 1}: Measurement is required")

                if not measurement_type:
                    raise ValueError(f"Entry {idx + 1}: Type is required")

                if not skip_mes and input_value in [None, ""]:
                    raise ValueError(f"Entry {idx + 1}: Input value is required")

                if not group:
                    raise ValueError(f"Entry {idx + 1}: Group is required")

                if not entry_no:
                    raise ValueError(f"Entry {idx + 1}: Entry No is required")

                allowed_groups = ["F", "M", "L"]
                if group not in allowed_groups:
                    raise ValueError(f"Entry {idx + 1}: Invalid group. Use F, M or L.")

                allowed_d_types = ["STD", "FR", "FL", "BR", "BL"]
                if d_type not in allowed_d_types:
                    raise ValueError(
                        f"Entry {idx + 1}: Invalid d_type. Use STD, FR, FL, BR or BL."
                    )

                if not skip_mes:
                    try:
                        input_value = Decimal(str(input_value))
                    except (InvalidOperation, ValueError):
                        raise ValueError(f"Entry {idx + 1}: Invalid input value")

                if standard not in [None, ""]:
                    try:
                        standard = Decimal(str(standard))
                    except (InvalidOperation, ValueError):
                        standard = None
                else:
                    standard = None

                if tolerance not in [None, ""]:
                    try:
                        tolerance = Decimal(str(tolerance))
                    except (InvalidOperation, ValueError):
                        tolerance = None
                else:
                    tolerance = None

                if pcs in [None, ""]:
                    pcs = None
                else:
                    try:
                        pcs = int(pcs)
                    except (ValueError, TypeError):
                        pcs = None

                try:
                    set_no = int(entry_no.split("-")[0])
                except (ValueError, IndexError):
                    raise ValueError(f"Entry {idx + 1}: Invalid entry_no. Example: 1-1")

                measurement_entry = MeasurementEntry.objects.create(
                    order_no=order_no,
                    top_bottom=top_bottom,
                    measurement=measurement,
                    type=measurement_type,
                    group=group,
                    d_type=d_type,
                    entry_no=entry_no,
                    mes_order=mes_order,
                    skip_mes=skip_mes,
                )

                created_entries.append({
                    "id": measurement_entry.id,
                    "mes_id": mes_id,
                    "order_no": measurement_entry.order_no,
                    "top_bottom": measurement_entry.top_bottom,
                    "measurement": measurement_entry.measurement,
                    "type": measurement_entry.type,
                    "group": measurement_entry.group,
                    "d_type": measurement_entry.d_type,
                    "entry_no": measurement_entry.entry_no,
                    "mes_order": measurement_entry.mes_order,
                    "skip_mes": measurement_entry.skip_mes,
                    "created_at": measurement_entry.created_at.isoformat(),
                })
            except Exception as exc:
                errors.append({
                    "index": idx,
                    "message": str(exc),
                    "payload": payload,
                })

        if errors and not created_entries:
            return JsonResponse({
                "success": False,
                "message": errors[0]["message"],
                "errors": errors,
            }, status=400)

        if errors:
            return JsonResponse({
                "success": True,
                "message": (
                    f"Saved {len(created_entries)} measurement(s) successfully. "
                    f"{len(errors)} failed."
                ),
                "data": {
                    "saved_count": len(created_entries),
                    "failed_count": len(errors),
                    "entries": created_entries,
                    "errors": errors,
                },
            }, status=200)

        if len(payloads) == 1:
            return JsonResponse({
                "success": True,
                "message": "Measurement saved successfully",
                "data": created_entries[0],
            })

        return JsonResponse({
            "success": True,
            "message": f"{len(created_entries)} measurement(s) saved successfully",
            "data": {
                "saved_count": len(created_entries),
                "entries": created_entries,
            },
        })

        # ==========================================
        # GET DATA
        # ==========================================

    except json.JSONDecodeError:

        return JsonResponse({
            "success": False,
            "message": "Invalid JSON"
        }, status=400)

    except Exception as e:

        print(
            "Save Measurement Error:",
            str(e)
        )

        return JsonResponse({
            "success": False,
            "message": "Unable to save measurement",
            "error": str(e)
        }, status=500)


@require_GET
def measuremententry_load(request):
    order_no = str(request.GET.get("ordno", "")).strip()
    top_bottom = str(request.GET.get("tob_bottom", "")).strip()
    measurement_type = str(request.GET.get("ty", "")).strip()

    if not order_no or not top_bottom or not measurement_type:
        return JsonResponse({
            "success": False,
            "message": "ordno, tob_bottom and ty are required",
            "data": [],
        }, status=400)

    entries = MeasurementEntry.objects.filter(
        order_no=order_no,
        top_bottom=top_bottom,
        type=measurement_type,
    ).order_by("entry_no", "id")

    data = [
        {
            "id": entry.id,
            "mes_id": entry.id,
            "mesurement_name": entry.measurement,
            "group": entry.group,
            "d_type": entry.d_type,
            "entry_no": entry.entry_no,
            "mes_order": entry.mes_order,
            "input_value": "",
            "skip_mes": entry.skip_mes,
        }
        for entry in entries
    ]

    return JsonResponse({
        "success": True,
        "count": len(data),
        "data": data,
    })


@csrf_exempt
def measuremententry_delete(request):
    if request.method != "DELETE":
        return JsonResponse({
            "success": False,
            "message": "DELETE method required",
        }, status=405)

    order_no = str(request.GET.get("ordno", "")).strip()
    top_bottom = str(request.GET.get("tob_bottom", "")).strip()
    measurement_type = str(request.GET.get("ty", "")).strip()

    if not order_no or not top_bottom or not measurement_type:
        return JsonResponse({
            "success": False,
            "message": "ordno, tob_bottom and ty are required",
        }, status=400)

    deleted_count, _ = MeasurementEntry.objects.filter(
        order_no=order_no,
        top_bottom=top_bottom,
        type=measurement_type,
    ).delete()

    return JsonResponse({
        "success": True,
        "deleted_count": deleted_count,
        "message": "All saved measurements deleted successfully",
    })


@api_view(["POST"])
def save_measurementss(request):
    try:
        data = request.data

        print("SAVE REQUEST:")
        print(data)

        jobno = data.get("jobno")
        bundle_no = data.get("bundle_no")
        plan_no = str(data.get("plan_no") or "").strip()
        tob_bottom = data.get("tob_bottom")
        pcs = data.get("pcs")
        ratio = data.get("ratio")
        color = data.get("color")
        size = data.get("size")

        if not jobno:
            return Response(
                {
                    "success": False,
                    "message": "Job No is required"
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        if not bundle_no:
            return Response(
                {
                    "success": False,
                    "message": "Bundle No is required"
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        if not plan_no:
            return Response(
                {
                    "success": False,
                    "message": "Plan No is required"
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        master = MeasurementMas.objects.filter(
            jobno=jobno,
            bundle_no=bundle_no,
            plan_no=plan_no,
        ).first()

        if master and master.status:
            return Response(
                {
                    "success": False,
                    "message": "This bundle is already finalized and cannot be edited"
                },
                status=status.HTTP_409_CONFLICT
            )

        mes_id = data.get("mes_id")
        mesurement_name = data.get("mesurement_name")
        d_type = str(data.get("d_type") or "").strip().upper()
        standard = data.get("standard")
        tol = data.get("tol")
        group = str(data.get("group") or "").strip().upper()
        input_value = data.get("input_value")

        # Keep the database columns separate even when an older client sends
        # a combined value such as F_BL.
        combined_type = d_type if "_" in d_type else group
        if "_" in combined_type:
            group, d_type = combined_type.split("_", 1)

        if input_value is None or input_value == "":
            return Response(
                {
                    "success": False,
                    "message": "Measurement value is required"
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        if not master:
            master = MeasurementMas.objects.create(
                jobno=jobno,
                bundle_no=bundle_no,
                plan_no=plan_no,
                tob_bottom=tob_bottom or "",
                pcs=int(pcs or 0),
                ratio=int(ratio or 0),
                color=color or "",
                size=size or "",
            )
        else:
            master.ratio = int(ratio or master.ratio or 1)
            master.save(update_fields=["ratio"])


        detail = MeasurementData.objects.filter(
            master=master,
            mes_id=mes_id or 0,
            mesurement_name=mesurement_name or "",
            group=group or "",
            d_type=d_type or ""
        ).first()


        if detail:

            detail.mesurement_name = mesurement_name or ""
            detail.standard = standard or ""
            detail.tol = tol or ""
            detail.input_value = str(input_value)

            detail.save()

            message = "Measurement updated successfully"

       

        else:

            detail = MeasurementData.objects.create(
                master=master,
                mes_id=mes_id or 0,
                mesurement_name=mesurement_name or "",
                d_type=d_type or "",
                standard=standard or "",
                tol=tol or "",
                group=group or "",
                input_value=str(input_value),
            )

            message = "Measurement saved successfully"

        return Response(
            {
                "success": True,
                "message": message,

                "master_id": master.id,

                "measurement_id": detail.id,

                "data": {
                    "jobno": master.jobno,
                    "bundle_no": master.bundle_no,
                    "mes_id": detail.mes_id,
                    "mesurement_name": detail.mesurement_name,
                    "group": detail.group,
                    "d_type": detail.d_type,
                    "input_value": detail.input_value,
                }
            },
            status=status.HTTP_200_OK
        )

    except Exception as e:

        print(
            "SAVE MEASUREMENT ERROR:",
            str(e)
        )

        return Response(
            {
                "success": False,
                "message": str(e),
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(["DELETE"])
def delete_measurementss(request):
    data = request.data
    jobno = str(data.get("jobno") or "").strip()
    bundle_no = str(data.get("bundle_no") or "").strip()
    plan_no = str(data.get("plan_no") or "").strip()
    mesurement_name = str(data.get("mesurement_name") or "").strip()
    group = str(data.get("group") or "").strip().upper()
    d_type = str(data.get("d_type") or "").strip().upper()

    if not all((jobno, bundle_no, plan_no)):
        return Response(
            {"success": False, "message": "Job No, Bundle No and Plan No are required"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    field_filters = (mesurement_name, group, d_type)
    if any(field_filters) and not all(field_filters):
        return Response(
            {"success": False, "message": "All measurement field details are required"},
            status=status.HTTP_400_BAD_REQUEST,
        )

    master = MeasurementMas.objects.filter(
        jobno=jobno,
        bundle_no=bundle_no,
        plan_no=plan_no,
    ).first()

    if not master:
        return Response(
            {"success": False, "message": "Saved measurement not found"},
            status=status.HTTP_404_NOT_FOUND,
        )

    details = MeasurementData.objects.filter(master=master)
    if all(field_filters):
        details = details.filter(
            mesurement_name=mesurement_name,
            group=group,
            d_type=d_type,
        )

    if not details.exists():
        return Response(
            {"success": False, "message": "Saved measurement not found"},
            status=status.HTTP_404_NOT_FOUND,
        )

    master.delete()

    return Response({"success": True, "message": "Measurements and bundle record deleted successfully"})


@api_view(["POST"])
def finalize_measurementss(request):
    jobno = str(request.data.get("jobno") or "").strip()
    bundle_no = str(request.data.get("bundle_no") or "").strip()
    plan_no = str(request.data.get("plan_no") or "").strip()

    if not jobno or not bundle_no or not plan_no:
        return Response(
            {
                "success": False,
                "message": "Job No, Bundle No and Plan No are required"
            },
            status=status.HTTP_400_BAD_REQUEST
        )

    master = MeasurementMas.objects.filter(
        jobno=jobno,
        bundle_no=bundle_no,
        plan_no=plan_no,
    ).first()

    if not master:
        return Response(
            {
                "success": False,
                "message": "No saved measurements found for this bundle"
            },
            status=status.HTTP_404_NOT_FOUND
        )

    master.status = True
    master.save(update_fields=["status"])

    return Response({
        "success": True,
        "master_id": master.id,
        "status": 1,
        "message": "All measurements finalized successfully",
    })
def qcroving_qcwise(request):
    if request.method == 'GET':
        try:
            # 1. Query parameters
            username = request.GET.get('username')
            from_date = request.GET.get('from_date')
            to_date = request.GET.get('to_date')

            # 2. Base QuerySet
            qc_final = qc_piece_final.objects.all()

            # 3. Date filtering
            if from_date and to_date:
                qc_final = qc_final.filter(date__date__range=[from_date, to_date])
            elif from_date:
                qc_final = qc_final.filter(date__date__gte=from_date)
            elif to_date:
                qc_final = qc_final.filter(date__date__lte=to_date)
            else:
                today = date.today()
                qc_final = qc_final.filter(date__date=today)

            # 4. Username filtering
            if username:
                matching_user_ids = User.objects.filter(
                    username__iexact=username
                ).values_list('id', flat=True)
                qc_final = qc_final.filter(user_id__in=matching_user_ids)

            # 5. Bulk fetch users
            user_ids = qc_final.values_list('user_id', flat=True).distinct()
            user_map = {
                u.id: u for u in User.objects.filter(id__in=user_ids)
            }

            # 6. Group by (username, first_name, jobno, product)
            grouped_data = {}

            for item in qc_final:
                user = user_map.get(item.user_id)
                u_name = user.username if user else None
                f_name = user.first_name if user else None

                # Composite grouping key
                group_key = (u_name, f_name, item.jobno, item.product)

                if group_key not in grouped_data:
                    grouped_data[group_key] = {
                        "date": item.date,
                        "jobno": item.jobno,
                        "bundle" : [],
                        "product": item.product,
                        "username": u_name,
                        "first_name": f_name,
                        "machine": [],
                        "_unique_bundles": set() #  Hidden set to track unique bundles
                    }

                # Add machine to list (avoid duplicates while keeping order)
                if item.machine_id and item.machine_id not in grouped_data[group_key]["machine"]:
                    grouped_data[group_key]["machine"].append(item.machine_id)

                if item.bundle_no and item.bundle_no not in grouped_data[group_key]["bundle"]:
                                    grouped_data[group_key]["bundle"].append(item.bundle_no)
                
                # Add bundle to set to track unique bundle count
                if item.bundle_no:
                    grouped_data[group_key]["_unique_bundles"].add(item.bundle_no)

            # 7. Finalize result format
            result = []
            for item_data in grouped_data.values():
                # Get the count of unique bundles
                item_data["bundle_count"] = len(item_data["_unique_bundles"])
                # Remove the temporary set before sending JSON
                del item_data["_unique_bundles"]
                
                result.append(item_data)

            return JsonResponse({
                "status": True,
                "message": "QC data fetched successfully",
                "count": len(result),
                "data": result
            })

        except Exception as e:
            return JsonResponse({
                "status": False,
                "message": "Something went wrong",
                "error": str(e)
            }, status=500)

    return JsonResponse({
        "status": False,
        "message": "Only GET method is allowed"
    }, status=405)


def format_work_minutes(total_minutes):
    total_minutes = int(total_minutes or 0)

    days = total_minutes // 1440
    remaining = total_minutes % 1440

    hours = remaining // 60
    minutes = remaining % 60

    parts = []

    # Days
    if days:
        parts.append(
            f"{days} day"
            if days == 1
            else f"{days} days"
        )

    # Hours
    if hours:
        parts.append(
            f"{hours} hour"
            if hours == 1
            else f"{hours} hours"
        )

    # Minutes
    if minutes:
        parts.append(
            f"{minutes} min"
            if minutes == 1
            else f"{minutes} mins"
        )

    if not parts:
        return "0 mins"

    return ", ".join(parts)


class CuttingMeasurementPendingAPIView(APIView):
    def get(self, request):
        today = date.today()
        qs = (
            ViewCuttingMeasurmentpending.objects
            .using("demo")
            .all()
        )
        today_completed_rows = qs.filter(
            done=1,
            done_dt__date=today
        ).order_by("-done_dt", "jobno", "planno", "row_num")
        today_completed_data = today_completed_rows.count()
        today_work_minutes = (
            today_completed_data * 5
        )
        jobs = {}
        for row in qs.order_by(
            "jobno",
            "planno",
            "row_num"
        ):
            jobno = (row.jobno or "").strip().upper()
            planno = row.planno
            if jobno not in jobs:
                jobs[jobno] = {}
            if planno not in jobs[jobno]:
                jobs[jobno][planno] = {
                    "planno": planno,
                    "topbottom_des": (
                        row.topbottom_des or ""
                    ),
                    "total_sizes": [],
                    "completed_sizes": [],
                    "pending_sizes": [],
                    "pending_work_mins": 0,
                }

            plan = jobs[jobno][planno]
            size = ""
            if row.name:

                size = str(row.name).strip()
            if size:
                plan["total_sizes"].append(
                    size
                )
            if row.done == 1:

                if size:

                    plan["completed_sizes"].append(
                        size
                    )
            else:
                if size:
                    plan["pending_sizes"].append(
                        size
                    )
                plan["pending_work_mins"] += 5
        result = []
        total_pending_work_minutes = 0
        total_plans = 0
        for jobno, plans in jobs.items():
            child_data = []
            for planno, plan in plans.items():
                unique_total_sizes = list(
                    dict.fromkeys(
                        plan["total_sizes"]
                    )
                )
                total_size_count = len(
                    unique_total_sizes
                )
                completed_sizes = list(
                    dict.fromkeys(
                        plan["completed_sizes"]
                    )
                )
                completed_count = len(
                    completed_sizes
                )
                pending_sizes = list(
                    dict.fromkeys(
                        plan["pending_sizes"]
                    )
                )
                pending_count = len(
                    pending_sizes
                )
                if pending_count == 0:
                    continue
                pending_work_minutes = (
                    plan["pending_work_mins"]
                )
                total_pending_work_minutes += (
                    pending_work_minutes
                )
                total_plans += 1
                child_data.append({
                    "planno": plan["planno"],
                    "topbottom_des": (
                        plan["topbottom_des"]
                    ),
                    "total_size": ",".join(
                        unique_total_sizes
                    ),

                    "total_size_count": (
                        total_size_count
                    ),
                    "completed": (
                        completed_count
                    ),

                    "completed_size": ",".join(
                        completed_sizes
                    ),
                    "Pending": (
                        pending_count
                    ),

                    "Pending_size": ",".join(
                        pending_sizes
                    ),
                    "work_mins": format_work_minutes(
                        pending_work_minutes
                    ),
                })
            if not child_data:
                continue
            result.append({

                "jobno": jobno,

                "data": child_data,
            })
        return Response({
            "today_completed_data": (
                today_completed_data
            ),
            "today_completed_rows": list(
                today_completed_rows.values(
                    "jobno",
                    "planno",
                    "topbottom_des",
                    "clrcombo",
                    "lotno",
                    "name",
                    "pc",
                    "done_dt",
                )
            ),
            "today_work_mins": (
                format_work_minutes(
                    today_work_minutes
                )
            ),
            "total_pending_work_mins": (
                format_work_minutes(
                    total_pending_work_minutes
                )
            ),
            "total_plans": total_plans,
            "data": result,
        })



def plan_data_copy(request):
    data = ViewPlandetailsWithratio.objects.using("demo").values()
    datas = list(data)
    return JsonResponse(datas, safe=False)


def get_measurement_details(request):
  plan_no = request.GET.get('plan_no')
  jobno = request.GET.get('jobno')
  tob_bottom = request.GET.get('tob_bottom')

  if not plan_no or not jobno or not tob_bottom:
    return JsonResponse({'error': 'Parameters missing'}, status=400)

  try:
    # 1. MeasurementMas filter panrom
    mas_obj = (
        MeasurementMas.objects
        .filter(plan_no=plan_no, jobno=jobno, tob_bottom=tob_bottom)
        .first()
    )

    if not mas_obj:
      return JsonResponse({'master': None, 'details': []})

    # 2. Master data dict convert
    master_data = {
        'id': mas_obj.id,
        'jobno': mas_obj.jobno,
        'bundle_no': mas_obj.bundle_no,
        'plan_no': mas_obj.plan_no,
        'tob_bottom': mas_obj.tob_bottom,
        'pcs': mas_obj.pcs,
        'ratio': mas_obj.ratio,
        'color': mas_obj.color,
        'size': mas_obj.size,
        'date': mas_obj.date,
        'status': mas_obj.status,
    }

    # 3. MeasurementData filter panrom
    details_qs = MeasurementData.objects.filter(
        master_id=mas_obj.id
    )
    details_data = list(details_qs.values())

    return JsonResponse({'master': master_data, 'details': details_data})

  except Exception as e:
    return JsonResponse({'error': str(e)}, status=500)


############## defect create #######################

def get_category_code(number):
    result = ""

    while number >= 0:
        result = chr((number % 26) + 65) + result
        number = (number // 26) - 1

    return result


def defect_data(defect):
    categories = defect.categories.all().order_by("id")

    return {
        "id": defect.id,
        "code": defect.code,
        "name": defect.name,
        "categories": [
            {
                "id": item.id,
                "category": item.category,
                "c_name": item.c_name,
                "top_bottom": item.top_bottom or "",
            }
            for item in categories
        ],
    }


@csrf_exempt
def defect_api(request):
    if request.method == "GET":
        defects = defect_code.objects.all().order_by("id")

        return JsonResponse(
            [defect_data(item) for item in defects],
            safe=False
        )

    if request.method == "POST":
        try:
            data = json.loads(request.body)

            code = data.get("code", "").strip()
            name = data.get("name", "").strip()

            if not code or not name:
                return JsonResponse(
                    {"error": "Code and name are required"},
                    status=400
                )

            defect = defect_code.objects.create(
                code=code,
                name=name
            )

            return JsonResponse(
                defect_data(defect),
                status=201
            )

        except json.JSONDecodeError:
            return JsonResponse(
                {"error": "Invalid JSON"},
                status=400
            )
        except IntegrityError:
            return JsonResponse(
                {"error": "Defect code already exists"},
                status=400
            )

    return JsonResponse(
        {"error": "Method not allowed"},
        status=405
    )


@csrf_exempt
def category_api(request, defect_id):
  try:
    defect = defect_code.objects.get(id=defect_id)
  except defect_code.DoesNotExist:
    return JsonResponse({"error": "Defect not found"}, status=404)

  if request.method == "GET":
    categories = defect.categories.all().order_by("id")
    data = [
        {
            "id": item.id,
            "category": item.category,
            "c_name": item.c_name,
            "top_bottom": item.top_bottom or "",
        }
        for item in categories
    ]
    return JsonResponse(data, safe=False)

  if request.method == "POST":
    try:
      data = json.loads(request.body)
      c_name = data.get("c_name", "").strip()
      top_bottom_list = data.get("top_bottom", [])

      if not c_name:
        return JsonResponse(
            {"error": "Category name is required"}, status=400
        )

      created_items = []

      with transaction.atomic():
        defect = defect_code.objects.select_for_update().get(id=defect_id)

        if not top_bottom_list:
          top_bottom_list = [None]

        # 1. Orey oru category code-ah generate panrom (e.g., "B")
        count = defect.categories.values("category").distinct().count()
        shared_category_code = get_category_code(count)

        for tb in top_bottom_list:
          # 2. Ella row-kum same category code-ah assign panrom
          item = defect_list.objects.create(
              defect=defect,
              category=shared_category_code,  # Same category code (e.g., B)
              c_name=c_name,
              top_bottom=tb if tb else None,
          )
          created_items.append({
              "id": item.id,
              "category": item.category,
              "c_name": item.c_name,
              "top_bottom": item.top_bottom or "",
          })

      return JsonResponse(created_items, safe=False, status=201)

    except json.JSONDecodeError:
      return JsonResponse({"error": "Invalid JSON"}, status=400)
    except Exception as e:
      return JsonResponse({"error": str(e)}, status=500)

  return JsonResponse({"error": "Method not allowed"}, status=405)