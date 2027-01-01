from django.db import models
from django.core.exceptions import ValidationError
import datetime
from django.utils import timezone
from django.db import models, transaction, IntegrityError
from django.core.exceptions import ValidationError

# class QcAdminMistake(models.Model):
#     name = models.CharField(max_length=100)
#     category = models.CharField(max_length=50)
#     code = models.CharField(max_length=50)
#     image = models.ImageField(upload_to='qc_admin_mistakes/')

#     def __str__(self):
#         return self.name


class QcAdminMistake(models.Model):

    DEPARTMENT_PREFIX = {
        "fabric": "F",
        "dyeing": "D",
        "knitting": "K",
        "cutting": "C",
        "printing": "P",
        "sewing": "S",
        "trimming_checking": "TC",
        "accessories": "A",
    }

    DEPARTMENT_CHOICES = [
        ("fabric", "Fabric"),
        ("dyeing", "Dyeing"),
        ("knitting", "Knitting"),
        ("cutting", "Cutting"),
        ("printing", "Printing"),
        ("sewing", "Sewing"),
        ("trimming_checking", "Trimming & Checking"),
        ("accessories", "Accessories"),
    ]

    DEFECT_CHOICES = [
        ("Minor Defects", "Minor Defects"),
        ("Major Defects", "Major Defects"),
        ("Critical Defects", "Critical Defects"),
        ("rowing_qc", "Rowing QC"),
    ]


    name = models.CharField(max_length=100)

    department = models.CharField(
        max_length=50,
        choices=DEPARTMENT_CHOICES
    )

    category = models.CharField(
        max_length=50,
        choices=DEFECT_CHOICES
    )

    code = models.CharField(
    max_length=20,
    editable=False
)

    image = models.ImageField(
        upload_to="qc_admin_mistakes/",
        blank=True,
        null=True
    )


    def save(self, *args, **kwargs):

        if not self.code:

            prefix = self.DEPARTMENT_PREFIX[self.department]

            last = (
                QcAdminMistake.objects
                .filter(department=self.department)
                .order_by("-id")
                .first()
            )

            if last:
                last_number = int(last.code.split("-")[1])
                next_number = last_number + 1
            else:
                next_number = 1


            # self.code = f"{prefix}-{next_number:04d}"
            self.code = f"{prefix}-{next_number}"


        super().save(*args, **kwargs)


    def __str__(self):
        return self.name
    

class Unit(models.Model):
    name = models.CharField(max_length=50)

    def __str__(self):
        return self.name


class Line(models.Model):
    unit = models.ForeignKey(Unit, on_delete=models.CASCADE, related_name="lines")
    line_number = models.IntegerField()

    class Meta:
        unique_together = ['unit', 'line_number']

    def __str__(self):
        return f"{self.unit.name} - Line {self.line_number}"


class qc_piece_data(models.Model):
    bundle_no = models.CharField(max_length=20)
    bundle_id = models.CharField(max_length=20)
    unit =models.IntegerField()
    line =models.IntegerField()
    jobno = models.CharField(max_length=50)
    product = models.CharField(max_length=100)
    color = models.CharField(max_length=100)
    size = models.CharField(max_length=50)
    total_pieces = models.IntegerField()
    piece_no = models.IntegerField()
    category = models.CharField(max_length=50)
    mistake_name = models.CharField(max_length=50)
    mistake_count = models.IntegerField()
    total_mistake = models.IntegerField()
    mistake_percentage = models.CharField(max_length=20)
    qc_type = models.CharField(max_length=50)
    user_id = models.IntegerField()
    date = models.DateTimeField()
    seq = models.CharField(max_length=100)
    machine_id = models.CharField(max_length=100)
    

class qc_piece_final(models.Model):
    bundle_no = models.CharField(max_length=20)
    bundle_id = models.CharField(max_length=20)
    unit =models.IntegerField()
    line =models.IntegerField()
    jobno = models.CharField(max_length=50)
    product = models.CharField(max_length=100)
    color = models.CharField(max_length=100)
    size = models.CharField(max_length=50)
    total_pieces = models.IntegerField()
    checked_piece = models.IntegerField()
    force_save = models.BooleanField(default=False)
    qc_type = models.CharField(max_length=50)
    user_id = models.IntegerField()
    date = models.DateTimeField()
    seq = models.CharField(max_length=100)
    machine_id = models.CharField(max_length=100)

class qc_hourly_approval(models.Model):

    unit = models.IntegerField()
    line = models.IntegerField()

    approval_hour = models.IntegerField()   # 1 to 6

    date = models.DateField()

    # Unit Incharge
    unit_incharge_user = models.IntegerField(null=True)
    unit_incharge_sign = models.ImageField(upload_to="digital_sign/", null=True)
    unit_incharge_time = models.DateTimeField(null=True)

    # OA
    oa_user = models.IntegerField(null=True)
    oa_sign = models.ImageField(upload_to="digital_sign/", null=True)
    oa_time = models.DateTimeField(null=True)

    # FM
    fm_user = models.IntegerField(null=True)
    fm_sign = models.ImageField(upload_to="digital_sign/", null=True)
    fm_time = models.DateTimeField(null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = (
            "unit",
            "line",
            "date",
            "approval_hour"
        )

class roving_qc_mistake(models.Model):
    qc_piece = models.ForeignKey(
        qc_piece_data,
        on_delete=models.CASCADE,
        related_name='roving_mistakes'
    )
    machine_id = models.CharField(max_length=20)
    operation = models.CharField(max_length=100)
    emb_id = models.CharField(max_length=100)

    shade_var = models.BooleanField(default=False)
    num_sticker = models.BooleanField(default=False)

    remark = models.CharField(max_length=200, blank=True, null=True)
    date = models.DateTimeField(auto_now_add=True)
    seq = models.CharField(max_length=100)
   

    def __str__(self):
        return f"{self.qc_piece.bundle_no} - {self.machine_id} - {self.operation}"


class machine_details(models.Model):
    Identity = models.CharField(max_length=100)
    Item = models.CharField(max_length=100)
    Description = models.CharField(max_length=100)
    mcgrp = models.CharField(max_length=50,blank=True, null=True)
    rental = models.BooleanField(default=False)


class MachineAllocation(models.Model):
    machine = models.ForeignKey(
        machine_details,
        on_delete=models.CASCADE,
        related_name="allocations"
    )

    unit = models.ForeignKey(
        Unit,
        on_delete=models.CASCADE,
    )

    line = models.ForeignKey(
        Line,
        on_delete=models.CASCADE,
    )

    allocated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        pass
        # constraints = [
        #     models.UniqueConstraint(fields=['machine'], name='one_machine_one_line')
        # ]

    def clean(self):
        if self.line.unit != self.unit:
            raise ValidationError("Selected line does not belong to the selected unit")

    def __str__(self):
        return f"{self.machine.identity} → {self.unit.name} - Line {self.line.line_number}"




class Empwisesal(models.Model):
    dept = models.CharField(max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    code = models.IntegerField(primary_key=True)
    name = models.CharField(max_length=100, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    salary = models.DecimalField(db_column='Salary', max_digits=18, decimal_places=2, blank=True, null=True)  # Field name made lowercase.
    night = models.DecimalField(max_digits=18, decimal_places=2, blank=True, null=True)
    sl = models.IntegerField(blank=True, null=True)
    orissa = models.CharField(max_length=3, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    grp1 = models.IntegerField(blank=True, null=True)
    grp2 = models.IntegerField(blank=True, null=True)
    wrkunit = models.CharField(max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    prs = models.CharField(max_length=5000, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    disprs = models.CharField(max_length=5000, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    hostel = models.CharField(db_column='Hostel', max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    roomdtls = models.CharField(db_column='Roomdtls', max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    shift_contract = models.CharField(db_column='Shift_Contract', max_length=1, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    reportsl = models.IntegerField(db_column='Reportsl', blank=True, null=True)  # Field name made lowercase.
    intercom = models.CharField(max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    mobile = models.CharField(max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    attach = models.CharField(max_length=1550, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    status = models.CharField(max_length=25, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    bank = models.CharField(db_column='Bank', max_length=200, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    accountdetails = models.CharField(db_column='Accountdetails', max_length=200, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    grp3 = models.IntegerField(blank=True, null=True)
    salary1 = models.DecimalField(db_column='Salary1', max_digits=18, decimal_places=2, blank=True, null=True)  # Field name made lowercase.
    otallowed = models.CharField(max_length=3, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    branch = models.CharField(max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    badd = models.CharField(max_length=200, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    ifscno = models.CharField(max_length=200, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    bank1 = models.CharField(max_length=200, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    branch1 = models.CharField(max_length=200, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    badd1 = models.CharField(max_length=200, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    ifscno1 = models.CharField(max_length=200, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    accountdetails1 = models.CharField(db_column='Accountdetails1', max_length=200, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    bact = models.IntegerField(blank=True, null=True)
    qualification = models.CharField(db_column='Qualification', max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    jdt = models.DateTimeField(blank=True, null=True)
    joindt = models.DateTimeField(db_column='JoinDt', blank=True, null=True)  # Field name made lowercase.
    resigndt = models.DateTimeField(db_column='resignDt', blank=True, null=True)  # Field name made lowercase.
    rdt = models.DateTimeField(blank=True, null=True)
    rsysdt = models.DateTimeField(blank=True, null=True)
    grp4 = models.IntegerField(blank=True, null=True)
    pftype = models.CharField(max_length=10, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    curwrkunit = models.CharField(db_column='CurWrkUnit', max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    sex = models.CharField(max_length=1, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    inch = models.CharField(max_length=3, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    nattgrp = models.CharField(max_length=20, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    northindian = models.CharField(max_length=3, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    inspection = models.CharField(db_column='Inspection', max_length=3, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    ins_incharge = models.CharField(db_column='Ins_Incharge', max_length=100, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    atharrecd = models.CharField(max_length=3, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    atharcdob = models.CharField(max_length=3, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    aempwatch = models.CharField(max_length=3, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    photo = models.CharField(max_length=400, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    empprs = models.CharField(db_column='Empprs', max_length=80, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    skilled = models.CharField(db_column='Skilled', max_length=10, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    ej = models.DateTimeField(blank=True, null=True)
    vanno = models.CharField(max_length=25, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    esino = models.CharField(max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    pfno = models.CharField(max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    ladd1 = models.CharField(db_column='LADD1', max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    padd1 = models.CharField(db_column='PADD1', max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    padd2 = models.CharField(db_column='PADD2', max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    pcity = models.CharField(db_column='PCITY', max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    pstate = models.CharField(db_column='PSTATE', max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    ppincode = models.CharField(db_column='PPINCODE', max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    emc = models.CharField(db_column='EMC', max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    ladd2 = models.CharField(db_column='LADD2', max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    lcity = models.CharField(db_column='LCITY', max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    lstate = models.CharField(db_column='LSTATE', max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    lpincode = models.CharField(db_column='LPINCODE', max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    hra_per = models.DecimalField(max_digits=18, decimal_places=2, blank=True, null=True)
    hra_amt = models.DecimalField(max_digits=18, decimal_places=2, blank=True, null=True)
    dob = models.DateTimeField(blank=True, null=True)
    relation = models.CharField(max_length=20, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    emc_pers = models.CharField(max_length=100, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    pcsrate = models.CharField(db_column='Pcsrate', max_length=3, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    p_inch = models.IntegerField(db_column='P_Inch', blank=True, null=True)  # Field name made lowercase.
    l = models.CharField(max_length=150, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    grpnew = models.IntegerField(db_column='grpNew', blank=True, null=True)  # Field name made lowercase.
    mon_lab = models.CharField(db_column='Mon_Lab', max_length=1, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    comm_lab = models.CharField(db_column='Comm_Lab', max_length=1, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    comm_amt = models.DecimalField(db_column='Comm_Amt', max_digits=18, decimal_places=2, blank=True, null=True)  # Field name made lowercase.
    comm_grp = models.CharField(db_column='Comm_grp', max_length=10, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    pcat = models.IntegerField(blank=True, null=True)
    dcs = models.IntegerField(blank=True, null=True)
    bg = models.CharField(max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    approved = models.CharField(db_column='Approved', max_length=1, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    reason = models.CharField(max_length=30, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    tasstaff = models.CharField(max_length=3, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    monthlysalary = models.CharField(db_column='MonthlySalary', max_length=1, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    mjoindt = models.DateField(blank=True, null=True)
    # ncat = models.ForeignKey('MempCategory', models.DO_NOTHING, blank=True, null=True)
    mcategory = models.CharField(max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    vc = models.TextField()  # This field type is a guess.
    # id = models.AutoField()
    aliasname = models.CharField(max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    whatsappgrp = models.CharField(db_column='WhatsappGrp', max_length=2000, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    createddt = models.DateTimeField(blank=True, null=True)
    modifieddt = models.DateTimeField(blank=True, null=True)
    dn = models.CharField(max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'EmpwiseSal'

from datetime import datetime

class emp_allocate(models.Model):
    emp_code = models.CharField(max_length=50)
    machine = models.ForeignKey(
        machine_details,
        on_delete=models.CASCADE,
        related_name="emp_allocations"
    )
    date = models.DateTimeField(default=timezone.now)
    unit = models.IntegerField()
    line = models.IntegerField()
    status = models.BooleanField(default=False)
    
    seq = models.CharField(max_length=500)
    jobno = models.CharField(max_length=100)
    top_bottom = models.CharField(max_length=100)
    emp_type = models.CharField(max_length=10)

class emp_online_offline_data(models.Model):
    id = models.AutoField(primary_key=True)
    allocate_id = models.IntegerField()
    is_online = models.BooleanField(default=False)
    is_offline = models.BooleanField(default=False)
    date = models.DateTimeField()

class sequency_data(models.Model):
    emp_allocate_id = models.ForeignKey(
        emp_allocate,
        on_delete=models.CASCADE,
        related_name="sequences"
    )
    seq = models.CharField(max_length=100, null=True, blank=True)
    jobno = models.CharField(max_length=100, null=True, blank=True)
    top_bottom = models.CharField(max_length=100, null=True, blank=True)
    date = models.DateTimeField(default=timezone.now)


class VueProcessSequence(models.Model):
    jobno = models.CharField(db_column='JOBNO', max_length=50)  # Field name made lowercase.
    topbottom_des = models.CharField(db_column='TopBottom_des', max_length=50, blank=True, null=True)  # Field name made lowercase.
    slno = models.BigIntegerField(blank=True, null=True)
    tbid = models.IntegerField(db_column='TBID')  # Field name made lowercase.
    trn = models.CharField(db_column='TRN', max_length=1)  # Field name made lowercase.
    sl = models.IntegerField(db_column='SL',primary_key=True)  # Field name made lowercase.
    sl1 = models.IntegerField(db_column='SL1')  # Field name made lowercase.
    prsid = models.IntegerField(db_column='PRSID')  # Field name made lowercase.
    process_des = models.CharField(db_column='Process_des', max_length=150, blank=True, null=True)  # Field name made lowercase.
    mc = models.CharField(max_length=20, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'Vue_Process_Sequence'

class VueUser(models.Model):
    code = models.IntegerField()
    name = models.CharField(max_length=100, blank=True, null=True)
    wunit = models.CharField(db_column='Wunit', max_length=70, blank=True, null=True)  # Field name made lowercase.
    cat = models.CharField(max_length=70, blank=True, null=True)
    photo = models.CharField(max_length=400, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'vue_user'

class Mas_contractor(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=4, unique=True, blank=True)

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.code:
            last = Mas_contractor.objects.order_by('-id').first()

            if last and last.code:
                last_number = int(last.code)
                new_number = last_number + 1
            else:
                new_number = 1

            self.code = f"{new_number:04d}"

        super().save(*args, **kwargs)



class MasContract(models.Model):
    contract_des = models.CharField(max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    contract_id = models.IntegerField(primary_key=True)  # Field name made lowercase.
    act = models.CharField(max_length=1, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    cat = models.CharField(max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    address = models.CharField(db_column='Address', max_length=1550, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    panno = models.CharField(db_column='PANNo', max_length=25, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    bill_name = models.CharField(db_column='Bill_Name', max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    ded = models.CharField(max_length=1, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    ty = models.CharField(max_length=1, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    ph3 = models.CharField(max_length=10, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    ph2 = models.CharField(max_length=10, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    ph1 = models.CharField(max_length=10, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    cid = models.IntegerField(db_column='CID', blank=True, null=True)  # Field name made lowercase.
    dedper = models.DecimalField(max_digits=18, decimal_places=2, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'Mas_contract'


class Cont_employee(models.Model):
    name = models.CharField(max_length=100)

    con_id = models.IntegerField(db_column='con_id')

    code = models.CharField(
        max_length=10,
        unique=True,
        blank=True
    )
    def __str__(self):
        return f"{self.name} ({self.code})"
    def save(self, *args, **kwargs):
        if self.code:
            kwargs['using'] = 'default'
            return super().save(*args, **kwargs)
        try:
            contractor = MasContract.objects.using('main').get(
                contract_id=self.con_id
            )
        except MasContract.DoesNotExist:
            raise ValueError(
                f"Contract with ID {self.con_id} does not exist."
            )

        prefix = str(contractor.contract_id)

        if len(prefix) + 2 > 10:
            raise ValidationError("Generated code exceeds max_length.")

        with transaction.atomic(using='default'):

            # Lock existing employees of this contractor
            codes = list(
                Cont_employee.objects.using('default')
                .select_for_update()
                .filter(con_id=self.con_id)
                .values_list('code', flat=True)
            )

            # Older codes used only the last 2 digits of the contract id
            # (630 -> 3001); they do not count towards the new sequence.
            sequences = [
                int(code[len(prefix):])
                for code in codes
                if code.startswith(prefix)
                and len(code) >= len(prefix) + 2
                and code[len(prefix):].isdigit()
            ]
            start = max(sequences, default=0) + 1

            # Staff codes share the same number range, and a staff record wins
            # when a code is looked up, so skip codes already in use.
            candidates = [f"{prefix}{seq:02d}" for seq in range(start, start + 200)]
            taken = {
                str(code).strip()
                for code in Empwisesal.objects.using('main')
                .filter(code__in=candidates)
                .values_list('code', flat=True)
            }
            taken.update(
                Cont_employee.objects.using('default')
                .filter(code__in=candidates)
                .values_list('code', flat=True)
            )
            new_code = next((c for c in candidates if c not in taken), None)
            if new_code is None or len(new_code) > 10:
                raise ValidationError("No free employee code for this contract.")

            self.code = new_code

            kwargs['using'] = 'default'

            super().save(*args, **kwargs)

    class Meta:
        db_table = 'qcapp_cont_employee'


class Needle_change(models.Model):
    machine = models.CharField(max_length=100)
    emp_code = models.CharField(max_length=50)
    line = models.CharField(max_length=10)
    unit = models.CharField(max_length=10)
    n_count=models.IntegerField()
    date = models.DateTimeField(auto_now_add=True)

class cut_sample_data(models.Model):
    jobno = models.CharField(max_length=50)
    bundle_no = models.CharField(max_length=50)
    bundle_id = models.CharField(max_length=50)
    pcs_no_r1 = models.IntegerField(null=True, blank=True)
    pcs_no_r2 = models.IntegerField(null=True, blank=True)
    pcs_no_r3 = models.IntegerField(null=True, blank=True)
    product = models.CharField(max_length=100)
    color = models.CharField(max_length=100)
    size = models.CharField(max_length=50)
    title = models.CharField(max_length=50)
    measurement_dtls = models.CharField(max_length=100)
    measurement = models.CharField(max_length=50)
    reading1 = models.CharField(max_length=50, blank=True, null=True)
    reading2 = models.CharField(max_length=50, blank=True, null=True)
    reading3 = models.CharField(max_length=50, blank=True, null=True)
    date = models.DateTimeField(auto_now_add=True)
    bf_ironing = models.BooleanField(default=False)
    af_ironing = models.BooleanField(default=False)

class cut_sample_data_final(models.Model):
    jobno = models.CharField(max_length=50)
    bundle_no = models.CharField(max_length=50)
    bundle_id = models.CharField(max_length=50)
    product = models.CharField(max_length=100)
    color = models.CharField(max_length=100)
    size = models.CharField(max_length=50)
    date = models.DateTimeField(auto_now_add=True)
    bf_ironing = models.BooleanField(default=False)
    af_ironing = models.BooleanField(default=False)
    force_save = models.BooleanField(default=False)

class VueUloginRole(models.Model):
    login_id = models.BigIntegerField(primary_key=True)
    username = models.CharField(max_length=150)
    role = models.CharField(max_length=50)

    class Meta:
        managed = False
        db_table = 'vue_ulogin_role'


class QcHourlyApproval(models.Model):
    id = models.BigAutoField(primary_key=True)
    unit = models.IntegerField()
    line = models.IntegerField()
    approval_hour = models.IntegerField()
    date = models.DateField()
    unit_incharge_user = models.IntegerField(blank=True, null=True)
    unit_incharge_sign = models.CharField(max_length=100, db_collation='Latin1_General_CI_AI', blank=True, null=True)
    unit_incharge_time = models.DateTimeField(blank=True, null=True)
    oa_user = models.IntegerField(blank=True, null=True)
    oa_sign = models.CharField(max_length=100, db_collation='Latin1_General_CI_AI', blank=True, null=True)
    oa_time = models.DateTimeField(blank=True, null=True)
    fm_user = models.IntegerField(blank=True, null=True)
    fm_sign = models.CharField(max_length=100, db_collation='Latin1_General_CI_AI', blank=True, null=True)
    fm_time = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'qcapp_qc_hourly_approval'
        
class MeasurementMas(models.Model):
    jobno = models.CharField(max_length=50)
    bundle_no = models.CharField(max_length=50)
    plan_no = models.CharField(max_length=50)
    tob_bottom = models.CharField(max_length=50)
    pcs = models.IntegerField()
    ratio = models.IntegerField()
    color = models.CharField(max_length=100)
    size = models.CharField(max_length=50)
    date = models.DateTimeField(auto_now_add=True)
    status = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.jobno} - {self.bundle_no}"


class MeasurementData(models.Model):
    master = models.ForeignKey(
        MeasurementMas,
        on_delete=models.CASCADE,
        related_name="measurements"
    )
    mes_id = models.IntegerField()
    mesurement_name = models.CharField(max_length=50)
    d_type = models.CharField(max_length=50)
    standard = models.CharField(max_length=50)
    tol = models.CharField(max_length=100)
    group = models.CharField(max_length=50)
    input_value = models.CharField(max_length=50)

    def __str__(self):
        return f"{self.mesurement_name} - {self.group}"



class MmstAssign(models.Model):
    ordno = models.CharField(max_length=50)
    tbid = models.IntegerField()
    measurdtls = models.CharField(max_length=80)
    name = models.CharField(db_column='Name', max_length=35)  # Field name made lowercase.
    meas = models.DecimalField(max_digits=18, decimal_places=2)
    ty = models.CharField(max_length=50, blank=True, null=True)
    tol = models.CharField(max_length=10, blank=True, null=True)
    topbottom_des = models.CharField(db_column='TopBottom_des', max_length=50, blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'mmst_assign'


from django.db import models


class MeasurementEntry(models.Model):
    id = models.BigAutoField(primary_key=True)
    order_no = models.CharField(
        max_length=50
    )
    top_bottom = models.CharField(
        max_length=100
    )
    measurement = models.CharField(
        max_length=150
    )
    type = models.CharField(
        max_length=50
    )
    group = models.CharField(
        max_length=10
    )
    d_type = models.CharField(
        max_length=10,
        default="STD"
    )
    entry_no = models.CharField(
        max_length=20
    )

    skip_mes = models.BooleanField(
        default=False
    )
    mes_order = models.IntegerField(
        default=0
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )
    updated_at = models.DateTimeField(
        auto_now=True
    )
    
    class Meta:
        db_table = 'qcapp_measuremententry'

    def __str__(self):
        return (
            f"{self.order_no} - "
            f"{self.measurement} - "
            f"{self.group} - "
            f"{self.d_type}"
        )
    
class ViewCuttingMeasurmentpending(models.Model):
    row_num = models.BigIntegerField(primary_key=True)
    planno = models.IntegerField()
    jobno = models.CharField(db_column='JobNo', max_length=50)  # Field name made lowercase.
    topbottom_des = models.CharField(db_column='TopBottom_des', max_length=50, blank=True, null=True)  # Field name made lowercase.
    clrcombo = models.CharField(db_column='Clrcombo', max_length=80)  # Field name made lowercase.
    lotno = models.CharField(db_column='LotNo', max_length=50)  # Field name made lowercase.
    name = models.CharField(db_column='Name', max_length=35)  # Field name made lowercase.
    pc = models.IntegerField(blank=True, null=True)
    markerclassification = models.CharField(db_column='MarKerClassification', max_length=50, blank=True, null=True)  # Field name made lowercase.
    done = models.IntegerField()
    done_dt = models.DateTimeField(db_column='DONE_DT', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'view_cutting_measurmentpending'



class ViewPlandetailsWithratio(models.Model):
    rowno = models.BigIntegerField(primary_key=True)  # Field name made lowercase.
    planno = models.IntegerField(db_column='Planno')  # Field name made lowercase.
    jobno = models.CharField(db_column='Jobno', max_length=50)  # Field name made lowercase.
    topbottom = models.CharField(max_length=50, blank=True, null=True)
    ratio = models.CharField(max_length=8000, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'view_plandetails_withratio'



class defect_code(models.Model):
    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.code} - {self.name}"


class defect_list(models.Model):
  defect = models.ForeignKey(
      defect_code, on_delete=models.CASCADE, related_name="categories"
  )
  category = models.CharField(max_length=10)
  c_name = models.CharField(max_length=100)
  top_bottom = models.CharField(max_length=100, blank=True, null=True)

  class Meta:
    constraints = [
        models.UniqueConstraint(
            # Inga top_bottom-um serthu unique constraint potrukom
            fields=["defect", "category", "top_bottom"],
            name="unique_defect_category_topbottom",
        )
    ]

  def __str__(self):
    return f"{self.defect.code} - {self.category} - {self.c_name}"
   

