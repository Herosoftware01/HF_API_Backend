from rest_framework import serializers
from django.conf import settings
from datetime import date
from django.utils import timezone
from django.db.models import Sum

from .models import QcAdminMistake,cut_sample_data_final,sequency_data,Cont_employee,Needle_change,Unit, Line, MachineAllocation, machine_details, emp_allocate,emp_online_offline_data,Empwisesal,VueProcessSequence


# class QcAdminMistakeSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = QcAdminMistake
#         fields = '__all__'

class QcAdminMistakeSerializer(serializers.ModelSerializer):

    class Meta:
        model = QcAdminMistake
        fields = "__all__"
        read_only_fields = [
            "code"
        ]

class LineSerializer(serializers.ModelSerializer):
    class Meta:
        model = Line
        fields = '__all__'

class MachineSerializer(serializers.ModelSerializer):
    class Meta:
        model = machine_details
        fields = ['id', 'Identity', 'Item', 'Description']

class UnitSerializer(serializers.ModelSerializer):
    class Meta:
        model = Unit
        fields = ['id', 'name']


from django.utils import timezone


class MachineAllocationSerializer(serializers.ModelSerializer):
    # Accept machine ID on write
    machine_id = serializers.PrimaryKeyRelatedField(queryset=machine_details.objects.all(), write_only=True)
    
    # Show machine details on read
    machine = MachineSerializer(read_only=True)

    employees = serializers.SerializerMethodField()
    needle_count = serializers.SerializerMethodField()
    needle_details = serializers.SerializerMethodField()
    sequence_info = serializers.SerializerMethodField()

    class Meta:
        model = MachineAllocation
        fields = ['id', 'machine', 'machine_id', 'unit', 'line', 'allocated_at', 'employees','needle_count','needle_details','sequence_info']  # ✅ include machine_id

    def get_selected_date(self):
        selected_date = self.context.get("selected_date")
        if isinstance(selected_date, date):
            return selected_date
        if selected_date:
            try:
                return date.fromisoformat(str(selected_date))
            except ValueError:
                pass
        return timezone.now().date()

    def validate(self, data):
        if data.get('line') and data.get('unit') and data['line'].unit != data['unit']:
            raise serializers.ValidationError("Selected line does not belong to the selected unit")
        return data

    def create(self, validated_data):
        machine = validated_data.pop('machine_id')
        allocation = MachineAllocation.objects.create(machine=machine, **validated_data)
        return allocation

    def get_employees(self, obj):
        selected_date = self.get_selected_date()
        latest_emp = (
            emp_allocate.objects
            .filter(
                machine_id=obj.machine.id,
                date__date=selected_date,
                unit=obj.unit.id,     # 👈 important
                line=obj.line.id      # 👈 important
            )
            .order_by('-date', '-id')
            .first()
        )

        if not latest_emp:
            return []
        
        # Get employee details from Empwisesal table
        emp_details = Empwisesal.objects.using('main').filter(code=latest_emp.emp_code).first()

        if emp_details:
            name = emp_details.name
            # photo = emp_details.photo
        else:
            cont_emp = Cont_employee.objects.filter(code=latest_emp.emp_code).first()
            name = cont_emp.name if cont_emp else "Unknown"
            # photo = None

        if emp_details and emp_details.photo:
            filename = emp_details.photo.split('\\')[-1]
            # Ensure no double slashes
            staff_url = settings.STAFF_IMAGES_URL.rstrip('/')
            photo_url = f"https://hfapi.herofashion.com/{staff_url}/{filename}"
        else:
            # Default profile picture if none exists
            photo_url = "https://hfapi.herofashion.com/media/noimage.png"

        # S = Shift, C = Contract (old rows saved before emp_type existed are derived)
        emp_type = str(latest_emp.emp_type or '').strip().upper()
        if emp_type not in ('S', 'C'):
            if emp_details:
                emp_type = str(emp_details.shift_contract or 'S').strip().upper() or 'S'
            else:
                emp_type = 'C'

        # Online / offline changes of this allocation, oldest first
        status_history = [
            {
                "status": "online" if row["is_online"] else "offline",
                "date": row["date"],
            }
            for row in emp_online_offline_data.objects
            .filter(allocate_id=latest_emp.id)
            .order_by("date", "id")
            .values("is_online", "date")
        ]

        return [
            {
                "allocation_id": latest_emp.id,
                "emp_code": latest_emp.emp_code,
                "name": str(name),
                "status": latest_emp.status,
                "photo":photo_url,
                "emp_type": emp_type,
                "allocated_at": latest_emp.date,
                "status_history": status_history,
            }
        ]
    
    def get_sequence_info(self, obj):
        selected_date = self.get_selected_date()

        latest_emp = (
            emp_allocate.objects
            .filter(
                machine=obj.machine,
                date__date=selected_date,
                unit=obj.unit.id,
                line=obj.line.id
            )
            .order_by('-date', '-id')
            .first()
        )

        if not latest_emp:
            return None

        seq_records = (
            sequency_data.objects
            .filter(emp_allocate_id=latest_emp)
            .order_by("id")
        )

        if not seq_records.exists():
            return None

        first_row = seq_records.first()

        return {
            "jobno": first_row.jobno,
            "top_bottom": first_row.top_bottom,
            # "sequence": " ~ ".join(
            #     seq_records.values_list("seq", flat=True)
            # )
            "sequence":latest_emp.seq
        }



    # ✅ Needle count (TODAY SUM)
    def get_needle_count(self, obj):
        selected_date = self.get_selected_date()

        total = (
            Needle_change.objects
            .filter(
                machine=obj.machine.Identity,   # ⚠️ important mapping
                date__date=selected_date,
                unit=str(obj.unit.id),
                line=str(obj.line.id)
            )
            .aggregate(total=Sum('n_count'))['total']
        )

        return total or 0
    
    def get_needle_details(self, obj):
        selected_date = self.get_selected_date()

        records = (
            Needle_change.objects
            .filter(
                machine=obj.machine.Identity,
                date__date=selected_date,
                unit=str(obj.unit.id),
                line=str(obj.line.id)
            )
            .order_by('-date')
        )

        return [
            {
                "time": r.date.strftime("%Y-%m-%d %H:%M:%S"),
                "count": r.n_count
            }
            for r in records
        ]
    
    
    

class EmpAllocateSerializer(serializers.ModelSerializer):
    class Meta:
        model = emp_allocate
        fields = ["emp_code"]



class VueProcessSequenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = VueProcessSequence
        fields = ['process_des', 'sl', 'prsid']




class MachineTrasnsferSerializer(serializers.ModelSerializer):

    machine_id = serializers.PrimaryKeyRelatedField(
        queryset=machine_details.objects.all(),
        source='machine'
    )
    machine = serializers.CharField(source='machine.Identity', read_only=True)
    unit_name = serializers.CharField(source='unit.name', read_only=True)
    line_number = serializers.IntegerField(source='line.line_number', read_only=True)

    class Meta:
        model = MachineAllocation
        fields = ['id', 'machine', 'machine_id', 'unit', 'unit_name', 'line', 'line_number', 'allocated_at']

    def validate(self, data):
        unit = data.get('unit', getattr(self.instance, 'unit', None))
        line = data.get('line', getattr(self.instance, 'line', None))
        machine = data.get('machine', getattr(self.instance, 'machine', None))

        # ✅ Line belongs to unit validation
        if line and unit and line.unit != unit:
            raise serializers.ValidationError("Selected line does not belong to the selected unit")

        # ✅ NEW CONDITION: employee allocation check
        # today = date.today()
        today = timezone.now().date()

        emp_exists = emp_allocate.objects.filter(
            machine=machine,
            date__date=today,
            status=True   # status = 1 (allocated)
        ).exists()

        if emp_exists:
            raise serializers.ValidationError(
                "An employee is already assigned today; mark them offline to allow transfer"
            )

        return data


class CutSampleSerializer(serializers.ModelSerializer):
    class Meta:
        model = cut_sample_data_final
        fields = '__all__'



from .models import MasContract, Cont_employee

class MasContractSerializer(serializers.ModelSerializer):
    class Meta:
        model = MasContract
        fields = ['contract_id', 'contract_des']

class ContEmployeeSerializer(serializers.ModelSerializer):
    contract_description = serializers.SerializerMethodField()

    class Meta:
        model = Cont_employee
        fields = ['id', 'name', 'con_id', 'code', 'contract_description']
        read_only_fields = ['code']

    def get_contract_description(self, obj):
        if not obj.con_id:
            return '-'
        try:
            contract = MasContract.objects.using('main').get(contract_id=obj.con_id)
            return contract.contract_des or 'No Description'
        except MasContract.DoesNotExist:
            return 'Unknown Contractor'

    def create(self, validated_data):
        con_id = validated_data.get('con_id')
        
        # 1. Fetch contractor from 'main' database
        try:
            contractor = MasContract.objects.using('main').get(contract_id=con_id)
            contractor_code_str = str(contractor.contract_id)
        except MasContract.DoesNotExist:
            raise serializers.ValidationError({"con_id": f"Contract with ID {con_id} does not exist."})

        # 2. Generate prefix (Last 2 digits of contract_id)
        prefix = contractor_code_str[-2:] if len(contractor_code_str) >= 2 else contractor_code_str.zfill(2)
        
        # 3. Find last employee sequence for this con_id in 'default' database
        last = Cont_employee.objects.using('default').filter(con_id=con_id).order_by('-id').first()

        if last and last.code:
            try:
                last_seq = int(last.code[-2:])
                new_seq = last_seq + 1
            except ValueError:
                new_seq = 1
        else:
            new_seq = 1

        # 4. Assign generated code
        validated_data['code'] = f"{prefix}{new_seq:02d}"

        # 5. Save using 'default' database
        employee = Cont_employee.objects.using('default').create(**validated_data)
        return employee
