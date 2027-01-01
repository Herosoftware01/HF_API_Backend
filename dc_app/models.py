from django.db import models
from django.core.files.storage import FileSystemStorage

network_storage = FileSystemStorage(
    location=r'\\10.1.21.11\d\DC_Reciver_image',
    base_url='/dc_receiver_images_network/' # The URL path used if you need to display it on the frontend
)

class ViewCuttingDelPrint(models.Model):
    rowno = models.BigIntegerField(db_column='RowNo', primary_key=True)  # Field name made lowercase.
    itemno = models.SmallIntegerField(db_column='ItemNo')  # Field name made lowercase.
    name = models.CharField(max_length=35)
    b = models.CharField(max_length=8000, blank=True, null=True)
    comboclr = models.CharField(max_length=50, blank=True, null=True)
    sizid = models.IntegerField(db_column='SizID')  # Field name made lowercase.
    noofpcs = models.IntegerField(blank=True, null=True)
    lotno = models.CharField(db_column='LotNo', max_length=10)  # Field name made lowercase.
    frkg = models.DecimalField(db_column='FRKG', max_digits=18, decimal_places=3, blank=True, null=True)  # Field name made lowercase.
    fdkg = models.DecimalField(db_column='FDKG', max_digits=18, decimal_places=3, blank=True, null=True)  # Field name made lowercase.
    frmt = models.DecimalField(db_column='FRMT', max_digits=18, decimal_places=3, blank=True, null=True)  # Field name made lowercase.
    fdmt = models.DecimalField(db_column='FDMT', max_digits=18, decimal_places=3, blank=True, null=True)  # Field name made lowercase.
    mbud = models.CharField(db_column='MBUD', max_length=100, blank=True, null=True)  # Field name made lowercase.
    dcaddres = models.CharField(max_length=750, blank=True, null=True)
    del_field = models.CharField(db_column='del', max_length=750, blank=True, null=True)  # Field renamed because it was a Python reserved word.
    id = models.IntegerField(db_column='ID')  # Field name made lowercase.
    dt = models.DateTimeField(db_column='Dt')  # Field name made lowercase.
    jobno = models.CharField(db_column='JobNo', max_length=50)  # Field name made lowercase.
    topbottom_des = models.CharField(db_column='TopBottom_des', max_length=50, blank=True, null=True)  # Field name made lowercase.
    sample_descr = models.CharField(db_column='Sample_Descr', max_length=50, blank=True, null=True)  # Field name made lowercase.
    username = models.CharField(db_column='Username', max_length=50, blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'view_cutting_del_print'

class CuttingPrintembdel(models.Model):
    rowno = models.BigIntegerField(db_column='RowNo', primary_key=True)  # Field name made lowercase.
    frm = models.CharField(max_length=750, blank=True, null=True)
    toad = models.CharField(max_length=750, blank=True, null=True)
    id = models.IntegerField()
    dt = models.DateTimeField()
    jobno = models.CharField(max_length=50)
    topbottom_des = models.CharField(db_column='TopBottom_des', max_length=50, blank=True, null=True)  # Field name made lowercase.
    process_des = models.CharField(db_column='Process_des', max_length=150, blank=True, null=True)  # Field name made lowercase.
    qrid = models.IntegerField(db_column='QRID')  # Field name made lowercase.
    comboclr = models.CharField(max_length=50)
    lotno = models.CharField(max_length=50)
    portion_des = models.CharField(db_column='Portion_des', max_length=50, blank=True, null=True)  # Field name made lowercase.
    name = models.CharField(db_column='Name', max_length=35)  # Field name made lowercase.
    noofpcs = models.IntegerField()
    username = models.CharField(db_column='Username', max_length=50, blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'vue_cutting_printembdel'

class ViewYarnProcessDelivery(models.Model):
    sl = models.BigIntegerField(db_column='Sl', primary_key=True)
    itemno1 = models.SmallIntegerField()
    companyid = models.SmallIntegerField()
    year = models.SmallIntegerField()
    n = models.CharField(db_column='N', max_length=19, blank=True, null=True)
    companyname = models.CharField(db_column='CompanyName', max_length=12)
    address1 = models.CharField(db_column='Address1', max_length=50, blank=True, null=True)
    address2 = models.CharField(db_column='Address2', max_length=50, blank=True, null=True)
    address3 = models.CharField(db_column='Address3', max_length=50, blank=True, null=True)
    phone1 = models.CharField(db_column='Phone1', max_length=50, blank=True, null=True)
    place = models.CharField(db_column='Place', max_length=66, blank=True, null=True)
    reg = models.CharField(db_column='Reg', max_length=36, blank=True, null=True)
    hed = models.CharField(db_column='Hed', max_length=44, blank=True, null=True)
    sup_name = models.CharField(db_column='sup_Name', max_length=35, blank=True, null=True)
    p_add1 = models.CharField(db_column='P_Add1', max_length=50, blank=True, null=True)
    p_add2 = models.CharField(db_column='P_Add2', max_length=50, blank=True, null=True)
    p_add3 = models.CharField(db_column='P_Add3', max_length=50, blank=True, null=True)
    p_gst = models.CharField(db_column='P_Gst', max_length=66, blank=True, null=True)
    dcno = models.IntegerField(db_column='DCNo')
    date = models.DateTimeField(db_column='Date')
    orderno = models.CharField(db_column='OrderNo', max_length=58, blank=True, null=True)
    style_no = models.CharField(db_column='Style_No', max_length=35)
    process_descr = models.CharField(db_column='Process_descr', max_length=35)
    department = models.CharField(db_column='Department', max_length=35)
    incharge = models.CharField(db_column='Incharge', max_length=35)
    yarn = models.CharField(db_column='Yarn', max_length=122, blank=True, null=True)
    mill = models.CharField(db_column='Mill', max_length=35, blank=True, null=True)
    full_bags = models.IntegerField(db_column='Full_Bags', blank=True, null=True)
    loose_bags = models.IntegerField(db_column='Loose_Bags', blank=True, null=True)
    full_cones = models.IntegerField(db_column='Full_Cones')
    loose_cones = models.IntegerField(db_column='Loose_Cones', blank=True, null=True)
    full_weight = models.DecimalField(db_column='Full_Weight', max_digits=18, decimal_places=4)
    loose_weight = models.DecimalField(db_column='Loose_Weight', max_digits=18, decimal_places=4)
    dye_clr = models.CharField(max_length=50, blank=True, null=True)
    duedate = models.DateTimeField(db_column='DueDate', blank=True, null=True)
    del_to = models.CharField(max_length=35)

    class Meta:
        managed = False
        db_table = 'view_yarn_process_delivery'


class ViewKnitDelivery(models.Model):
    sl = models.BigIntegerField(db_column='Sl', primary_key=True)  # Field name made lowercase.
    itemno1 = models.SmallIntegerField()
    companyid = models.SmallIntegerField()
    year = models.SmallIntegerField()
    n = models.CharField(db_column='N', max_length=19, blank=True, null=True)  # Field name made lowercase.
    companyname = models.CharField(db_column='CompanyName', max_length=12)  # Field name made lowercase.
    address1 = models.CharField(db_column='Address1', max_length=50, blank=True, null=True)  # Field name made lowercase.
    address2 = models.CharField(db_column='Address2', max_length=50, blank=True, null=True)  # Field name made lowercase.
    address3 = models.CharField(db_column='Address3', max_length=50, blank=True, null=True)  # Field name made lowercase.
    phone1 = models.CharField(db_column='Phone1', max_length=50, blank=True, null=True)  # Field name made lowercase.
    place = models.CharField(db_column='Place', max_length=66, blank=True, null=True)  # Field name made lowercase.
    reg = models.CharField(db_column='Reg', max_length=36, blank=True, null=True)  # Field name made lowercase.
    hed = models.CharField(db_column='Hed', max_length=22)  # Field name made lowercase.
    knit_name = models.CharField(db_column='Knit_Name', max_length=35, blank=True, null=True)  # Field name made lowercase.
    p_add1 = models.CharField(db_column='P_Add1', max_length=50, blank=True, null=True)  # Field name made lowercase.
    p_add2 = models.CharField(db_column='P_Add2', max_length=50, blank=True, null=True)  # Field name made lowercase.
    p_add3 = models.CharField(db_column='P_Add3', max_length=50, blank=True, null=True)  # Field name made lowercase.
    p_gst = models.CharField(db_column='P_Gst', max_length=66, blank=True, null=True)  # Field name made lowercase.
    dcno = models.IntegerField(db_column='DCNo')  # Field name made lowercase.
    date = models.DateTimeField(db_column='Date')  # Field name made lowercase.
    pgmo = models.IntegerField(db_column='PGMo')  # Field name made lowercase.
    pgm_date = models.DateTimeField(db_column='PGM_Date')  # Field name made lowercase.
    orderno = models.CharField(db_column='OrderNo', max_length=58, blank=True, null=True)  # Field name made lowercase.
    style_no = models.CharField(db_column='Style_No', max_length=35)  # Field name made lowercase.
    process_descr = models.CharField(db_column='Process_descr', max_length=35)  # Field name made lowercase.
    department = models.CharField(db_column='Department', max_length=35)  # Field name made lowercase.
    incharge = models.CharField(db_column='Incharge', max_length=35)  # Field name made lowercase.
    yarn = models.CharField(db_column='Yarn', max_length=122, blank=True, null=True)  # Field name made lowercase.
    mill = models.CharField(db_column='Mill', max_length=35, blank=True, null=True)  # Field name made lowercase.
    full_bags = models.IntegerField(db_column='Full_Bags')  # Field name made lowercase.
    loose_bags = models.IntegerField(db_column='Loose_Bags')  # Field name made lowercase.
    full_cones = models.IntegerField(db_column='Full_Cones', blank=True, null=True)  # Field name made lowercase.
    loose_cones = models.IntegerField(db_column='Loose_Cones', blank=True, null=True)  # Field name made lowercase.
    full_weight = models.DecimalField(db_column='Full_Weight', max_digits=18, decimal_places=4)  # Field name made lowercase.
    loose_weight = models.DecimalField(db_column='Loose_Weight', max_digits=18, decimal_places=4)  # Field name made lowercase.
    employeename = models.CharField(max_length=35)

    class Meta:
        managed = False
        db_table = 'view_knit_delivery'


class VueAccProdDel(models.Model):
    rowno = models.BigIntegerField(db_column='RowNo', primary_key=True)  # Field name made lowercase.
    name = models.CharField(db_column='Name', max_length=35, blank=True, null=True)  # Field name made lowercase.
    altquantity = models.DecimalField(db_column='AltQuantity', max_digits=18, decimal_places=4)  # Field name made lowercase.
    auom = models.CharField(max_length=25)
    auomscale = models.IntegerField()
    quantity = models.DecimalField(max_digits=18, decimal_places=4)
    uom = models.CharField(max_length=25, blank=True, null=True)
    uomscale = models.IntegerField(blank=True, null=True)
    siz = models.CharField(max_length=50)
    colour = models.CharField(max_length=50)
    acc_grp = models.CharField(max_length=35)
    acc_name = models.CharField(max_length=35)
    incharge = models.CharField(max_length=35)
    frmdpt = models.CharField(max_length=35)
    todept = models.CharField(max_length=35)
    supplier = models.CharField(max_length=35)
    supadd1 = models.CharField(max_length=50)
    supadd2 = models.CharField(max_length=50)
    supadd3 = models.CharField(max_length=50)
    supgst = models.CharField(max_length=66)
    n = models.CharField(db_column='N', max_length=19, blank=True, null=True)  # Field name made lowercase.
    year = models.SmallIntegerField(db_column='Year')  # Field name made lowercase.
    companyid = models.SmallIntegerField(db_column='CompanyID')  # Field name made lowercase.
    no = models.IntegerField()
    date = models.DateTimeField(db_column='Date')  # Field name made lowercase.
    orderno = models.CharField(db_column='OrderNo', max_length=50, blank=True, null=True)  # Field name made lowercase.
    companyname = models.CharField(max_length=12)
    address1 = models.CharField(db_column='Address1', max_length=50, blank=True, null=True)  # Field name made lowercase.
    address2 = models.CharField(db_column='Address2', max_length=50, blank=True, null=True)  # Field name made lowercase.
    address3 = models.CharField(db_column='Address3', max_length=50, blank=True, null=True)  # Field name made lowercase.
    place = models.CharField(max_length=66, blank=True, null=True)
    regno = models.CharField(db_column='RegNo', max_length=20, blank=True, null=True)  # Field name made lowercase.
    phone1 = models.CharField(db_column='Phone1', max_length=50, blank=True, null=True)  # Field name made lowercase.
    loginemployee = models.CharField(max_length=35, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'vue_acc_prod_del'


class VueAccProcDel(models.Model):
    rowno = models.BigIntegerField(db_column='RowNo', primary_key=True)  # Field name made lowercase.
    name = models.CharField(db_column='Name', max_length=35, blank=True, null=True)  # Field name made lowercase.
    altquantity = models.DecimalField(db_column='AltQuantity', max_digits=18, decimal_places=4)  # Field name made lowercase.
    auom = models.CharField(max_length=25)
    auomscale = models.IntegerField()
    quantity = models.DecimalField(max_digits=18, decimal_places=4)
    uom = models.CharField(max_length=25, blank=True, null=True)
    uomscale = models.IntegerField(blank=True, null=True)
    siz = models.CharField(max_length=50)
    colour = models.CharField(max_length=50)
    acc_grp = models.CharField(max_length=35)
    acc_name = models.CharField(max_length=35)
    incharge = models.CharField(max_length=1)
    frmdpt = models.CharField(max_length=35)
    todept = models.CharField(max_length=1)
    supplier = models.CharField(max_length=35)
    supadd1 = models.CharField(max_length=50)
    supadd2 = models.CharField(max_length=50)
    supadd3 = models.CharField(max_length=50)
    supgst = models.CharField(max_length=66)
    n = models.CharField(db_column='N', max_length=19, blank=True, null=True)  # Field name made lowercase.
    duedate = models.DateTimeField(db_column='DueDate', blank=True, null=True)  # Field name made lowercase.
    no = models.IntegerField()
    date = models.DateTimeField(db_column='Date')  # Field name made lowercase.
    orderno = models.CharField(db_column='OrderNo', max_length=50, blank=True, null=True)  # Field name made lowercase.
    companyid = models.SmallIntegerField(db_column='CompanyID')  # Field name made lowercase.
    companyname = models.CharField(max_length=12)
    address1 = models.CharField(db_column='Address1', max_length=50, blank=True, null=True)  # Field name made lowercase.
    address2 = models.CharField(db_column='Address2', max_length=50, blank=True, null=True)  # Field name made lowercase.
    address3 = models.CharField(db_column='Address3', max_length=50, blank=True, null=True)  # Field name made lowercase.
    place = models.CharField(max_length=66, blank=True, null=True)
    regno = models.CharField(db_column='RegNo', max_length=20, blank=True, null=True)  # Field name made lowercase.
    phone1 = models.CharField(db_column='Phone1', max_length=50, blank=True, null=True)  # Field name made lowercase.
    dye_clr = models.CharField(max_length=50, blank=True, null=True)
    loginemployee = models.CharField(db_column='LoginEmployee', max_length=35, blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'vue_acc_proc_del'


class VueAccInhTransfer(models.Model):
    rowno = models.BigIntegerField(db_column='RowNo', primary_key=True)  # Field name made lowercase.
    altquantity = models.DecimalField(db_column='AltQuantity', max_digits=18, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    auom = models.CharField(max_length=25, blank=True, null=True)
    auomscale = models.IntegerField(blank=True, null=True)
    quantity = models.DecimalField(max_digits=18, decimal_places=4)
    uom = models.CharField(max_length=25, blank=True, null=True)
    uomscale = models.IntegerField(blank=True, null=True)
    siz = models.CharField(max_length=50, blank=True, null=True)
    colour = models.CharField(max_length=50, blank=True, null=True)
    acc_grp = models.CharField(max_length=35)
    acc_name = models.CharField(max_length=35)
    incharge = models.CharField(max_length=35)
    frmdpt = models.CharField(max_length=35)
    todept = models.CharField(max_length=35)
    n = models.CharField(db_column='N', max_length=19, blank=True, null=True)  # Field name made lowercase.
    date = models.DateTimeField(db_column='Date')  # Field name made lowercase.
    orderno = models.CharField(db_column='OrderNo', max_length=50, blank=True, null=True)  # Field name made lowercase.
    no = models.IntegerField()
    companyid = models.SmallIntegerField(db_column='CompanyID')  # Field name made lowercase.
    companyname = models.CharField(max_length=12)
    address1 = models.CharField(db_column='Address1', max_length=50, blank=True, null=True)  # Field name made lowercase.
    address2 = models.CharField(db_column='Address2', max_length=50, blank=True, null=True)  # Field name made lowercase.
    address3 = models.CharField(db_column='Address3', max_length=50, blank=True, null=True)  # Field name made lowercase.
    place = models.CharField(max_length=66, blank=True, null=True)
    regno = models.CharField(db_column='RegNo', max_length=20, blank=True, null=True)  # Field name made lowercase.
    phone1 = models.CharField(db_column='Phone1', max_length=50, blank=True, null=True)  # Field name made lowercase.
    employee_name = models.CharField(max_length=35)

    class Meta:
        managed = False
        db_table = 'vue_acc_inh_transfer'



class ViewFabricDeliveryProcess(models.Model):
    companyid = models.SmallIntegerField(db_column='CompanyID')  # Field name made lowercase.
    year = models.SmallIntegerField(db_column='Year')  # Field name made lowercase.
    no = models.IntegerField(db_column='No', primary_key=True)  # Field name made lowercase.
    date = models.DateTimeField(db_column='Date')  # Field name made lowercase.
    orderno = models.CharField(db_column='OrderNo', max_length=50, blank=True, null=True)  # Field name made lowercase.
    duedate = models.DateTimeField(db_column='DueDate', blank=True, null=True)  # Field name made lowercase.
    lotno = models.SmallIntegerField(db_column='LotNo', blank=True, null=True)  # Field name made lowercase.
    name = models.CharField(db_column='Name', max_length=35)  # Field name made lowercase.
    su_name = models.CharField(db_column='su_Name', max_length=35, blank=True, null=True)  # Field name made lowercase.
    su_add1 = models.CharField(max_length=50, blank=True, null=True)
    su_add2 = models.CharField(max_length=50, blank=True, null=True)
    su_pin = models.CharField(max_length=15, blank=True, null=True)
    su_gst = models.CharField(max_length=50, blank=True, null=True)
    cmpy_phone1 = models.CharField(max_length=50, blank=True, null=True)
    companyname = models.CharField(max_length=12)
    cmpy_add1 = models.CharField(max_length=50, blank=True, null=True)
    cmpy_add2 = models.CharField(max_length=50, blank=True, null=True)
    cmpy_place = models.CharField(max_length=66, blank=True, null=True)
    cmpy_gst = models.CharField(max_length=20, blank=True, null=True)
    cmpy_state = models.CharField(max_length=34, blank=True, null=True)
    clr_name = models.CharField(max_length=50, blank=True, null=True)
    del_unit = models.CharField(max_length=35, blank=True, null=True)
    itemno1 = models.SmallIntegerField(db_column='ItemNo1')  # Field name made lowercase.
    ty = models.CharField(max_length=35)
    fab = models.CharField(max_length=35)
    gsm = models.SmallIntegerField(db_column='GSM', blank=True, null=True)  # Field name made lowercase.
    dia = models.CharField(max_length=35)
    finaldia = models.CharField(db_column='FinalDia', max_length=20, blank=True, null=True)  # Field name made lowercase.
    rolls = models.IntegerField(db_column='Rolls')  # Field name made lowercase.
    quantity = models.IntegerField(db_column='Quantity')  # Field name made lowercase.
    weight = models.DecimalField(db_column='Weight', max_digits=18, decimal_places=4)  # Field name made lowercase.
    yarninfo = models.CharField(db_column='YarnInfo', max_length=971, blank=True, null=True)  # Field name made lowercase.
    style = models.CharField(max_length=35)
    state_name = models.CharField(db_column='state_Name', max_length=30, blank=True, null=True)  # Field name made lowercase.
    state_code = models.CharField(max_length=2, blank=True, null=True)
    place = models.CharField(max_length=35, blank=True, null=True)
    login = models.CharField(max_length=35, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'view_fabric_delivery_process'


class ViewUnitPcdelivery(models.Model):
    slno = models.BigIntegerField(primary_key=True)
    frm = models.CharField(max_length=750, blank=True, null=True)
    tou = models.CharField(max_length=750, blank=True, null=True)
    dcno = models.IntegerField()
    dt = models.DateTimeField(blank=True, null=True)
    jobno = models.CharField(db_column='JobNo', max_length=50, blank=True, null=True)
    topbottom_des = models.CharField(db_column='TopBottom_des', max_length=50, blank=True, null=True)
    trstype = models.CharField(max_length=50, blank=True, null=True)
    clr = models.CharField(max_length=50, blank=True, null=True)
    lotno = models.CharField(max_length=10, blank=True, null=True)
    siz = models.CharField(max_length=50, blank=True, null=True)
    bdlno = models.IntegerField(blank=True, null=True)
    pcs = models.IntegerField(blank=True, null=True)
    pc = models.CharField(max_length=8000, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'view_unit_pcdelivery'


class ViewCutsecFabricdelivery(models.Model):
    rlno = models.CharField(db_column='RlNo', max_length=50, primary_key=True)
    dcaddres = models.CharField(max_length=750, blank=True, null=True)
    delto = models.CharField(max_length=750, blank=True, null=True)
    dt = models.DateTimeField(db_column='Dt')
    dcno = models.IntegerField()
    purpose_name = models.CharField(db_column='Purpose_Name', max_length=80)
    jobno = models.CharField(max_length=50, blank=True, null=True)
    clr = models.CharField(max_length=50, blank=True, null=True)
    fab = models.CharField(max_length=35)
    lotno = models.CharField(max_length=10, blank=True, null=True)
    name = models.CharField(db_column='Name', max_length=35)
    wgtkgs = models.DecimalField(db_column='WgtKgs', max_digits=18, decimal_places=3)
    mtr = models.DecimalField(max_digits=18, decimal_places=2, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'view_cutsec_fabricdelivery'


class ViewGdwnFabricDeliveryPlan(models.Model):
    slno = models.BigIntegerField(db_column='SlNo', primary_key=True)  # Field name made lowercase.
    frm = models.CharField(max_length=11)
    todept = models.CharField(max_length=12)
    dcno = models.IntegerField()
    dt = models.DateTimeField(db_column='Dt')  # Field name made lowercase.
    jobno = models.CharField(db_column='JobNo', max_length=50)  # Field name made lowercase.
    markerno = models.IntegerField(db_column='MarkerNo')  # Field name made lowercase.
    lotno = models.CharField(max_length=50)
    colour = models.CharField(db_column='Colour', max_length=50, blank=True, null=True)  # Field name made lowercase.
    dia = models.CharField(db_column='Dia', max_length=35)  # Field name made lowercase.
    rls = models.IntegerField(blank=True, null=True)
    kg = models.DecimalField(max_digits=38, decimal_places=3, blank=True, null=True)
    mtr = models.DecimalField(max_digits=38, decimal_places=2, blank=True, null=True)
    rlno = models.CharField(max_length=8000, blank=True, null=True)
    username = models.CharField(max_length=50)

    class Meta:
        managed = False
        db_table = 'view_gdwn_fabric_delivery_plan'


class VueRibDeliveryDetails(models.Model):
    slno = models.BigIntegerField(db_column='SlNo', primary_key=True)  # Field name made lowercase.
    itemno = models.SmallIntegerField(db_column='ItemNo')  # Field name made lowercase.
    dcaddres = models.CharField(max_length=750, blank=True, null=True)
    deladd = models.CharField(max_length=750, blank=True, null=True)
    dc = models.IntegerField()
    dt = models.DateTimeField()
    jobno = models.CharField(max_length=50)
    topbottom_des = models.CharField(db_column='TopBottom_des', max_length=50, blank=True, null=True)  # Field name made lowercase.
    trstype = models.IntegerField()
    s = models.CharField(max_length=50, blank=True, null=True)
    c = models.CharField(max_length=101, blank=True, null=True)
    lotno = models.CharField(db_column='LOTNO', max_length=10, blank=True, null=True)  # Field name made lowercase.
    siz = models.CharField(max_length=35)
    delpc = models.IntegerField()
    username = models.CharField(db_column='Username', max_length=50, blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'vue_rib_delivery_details'



class ViewMistakeqtyPrint(models.Model):
    frm = models.CharField(max_length=750, blank=True, null=True)
    toad = models.CharField(max_length=750, blank=True, null=True)
    dcno = models.IntegerField(primary_key=True)
    dt = models.DateTimeField()
    jobno = models.CharField(db_column='Jobno', max_length=50)  # Field name made lowercase.
    topbottom_des = models.CharField(db_column='TopBottom_des', max_length=50, blank=True, null=True)  # Field name made lowercase.
    mistake_des = models.CharField(db_column='Mistake_des', max_length=50, blank=True, null=True)  # Field name made lowercase.
    color = models.CharField(db_column='Color', max_length=50)  # Field name made lowercase.
    lotno = models.CharField(db_column='Lotno', max_length=50)  # Field name made lowercase.
    qty = models.IntegerField(db_column='Qty')  # Field name made lowercase.
    trstype = models.CharField(db_column='Trstype', max_length=50)  # Field name made lowercase.
    username = models.CharField(db_column='Username', max_length=50, blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'view_mistakeqty_print'

class ViewFabricDeliveryRepl(models.Model):
    slno = models.BigIntegerField(db_column='SlNo', primary_key=True)  # Field name made lowercase.
    frm = models.CharField(max_length=11)
    todept = models.CharField(max_length=20, blank=True, null=True)
    dcno = models.IntegerField()
    dt = models.DateTimeField(db_column='Dt')  # Field name made lowercase.
    jobno = models.CharField(db_column='JobNo', max_length=50)  # Field name made lowercase.
    markerno = models.IntegerField(db_column='MarkerNo', blank=True, null=True)  # Field name made lowercase.
    lotno = models.CharField(max_length=50, blank=True, null=True)
    colour = models.CharField(db_column='Colour', max_length=50, blank=True, null=True)  # Field name made lowercase.
    dia = models.CharField(db_column='Dia', max_length=35)  # Field name made lowercase.
    rls = models.IntegerField(blank=True, null=True)
    kg = models.DecimalField(max_digits=38, decimal_places=3, blank=True, null=True)
    mtr = models.DecimalField(max_digits=38, decimal_places=2, blank=True, null=True)
    rlno = models.CharField(max_length=8000, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'view_fabric_delivery_repl'


class ViewGeneralDeiveryType1(models.Model):
    phone1 = models.CharField(db_column='Phone1', max_length=50, blank=True, null=True)  # Field name made lowercase.
    id = models.SmallIntegerField(primary_key=True)
    companyname = models.CharField(max_length=12, blank=True, null=True)
    address1 = models.CharField(db_column='Address1', max_length=50, blank=True, null=True)  # Field name made lowercase.
    address2 = models.CharField(db_column='Address2', max_length=50, blank=True, null=True)  # Field name made lowercase.
    address3 = models.CharField(db_column='Address3', max_length=50, blank=True, null=True)  # Field name made lowercase.
    place = models.CharField(max_length=66, blank=True, null=True)
    regno = models.CharField(db_column='RegNo', max_length=20, blank=True, null=True)  # Field name made lowercase.
    s = models.CharField(max_length=34, blank=True, null=True)
    suppliername = models.CharField(max_length=35, blank=True, null=True)
    sadd1 = models.CharField(max_length=50, blank=True, null=True)
    sadd2 = models.CharField(max_length=50, blank=True, null=True)
    sadd3 = models.CharField(max_length=50, blank=True, null=True)
    cityname = models.CharField(max_length=35, blank=True, null=True)
    statname = models.CharField(max_length=30, blank=True, null=True)
    code = models.CharField(db_column='Code', max_length=2, blank=True, null=True)  # Field name made lowercase.
    no = models.IntegerField(db_column='No')  # Field name made lowercase.
    date = models.DateTimeField(db_column='Date')  # Field name made lowercase.
    reference = models.CharField(db_column='Reference', max_length=20, blank=True, null=True)  # Field name made lowercase.
    incharge = models.CharField(max_length=35, blank=True, null=True)
    item = models.CharField(db_column='Item', max_length=50, blank=True, null=True)  # Field name made lowercase.
    quantity = models.DecimalField(db_column='Quantity', max_digits=18, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    uomname = models.CharField(max_length=25, blank=True, null=True)
    duedate = models.DateTimeField(db_column='DueDate', blank=True, null=True)  # Field name made lowercase.
    ty = models.CharField(max_length=10)
    dd1 = models.DateTimeField(blank=True, null=True)
    department = models.CharField(db_column='Department', max_length=50, blank=True, null=True)  # Field name made lowercase.
    qrid = models.CharField(max_length=24, blank=True, null=True)
    loginname = models.CharField(max_length=24, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'view_general_deivery_type1'

class ViewGenStockIssue(models.Model):
    qrdetails = models.CharField(db_column='QRDetails', max_length=30, blank=True, null=True)  # Field name made lowercase.
    companyname = models.CharField(max_length=12)
    address1 = models.CharField(db_column='Address1', max_length=50, blank=True, null=True)  # Field name made lowercase.
    address2 = models.CharField(db_column='Address2', max_length=50, blank=True, null=True)  # Field name made lowercase.
    address3 = models.CharField(db_column='Address3', max_length=50, blank=True, null=True)  # Field name made lowercase.
    place = models.CharField(max_length=66, blank=True, null=True)
    regno = models.CharField(db_column='RegNo', max_length=20, blank=True, null=True)  # Field name made lowercase.
    ph = models.CharField(max_length=17)
    to_dept = models.CharField(max_length=35)
    no = models.IntegerField(db_column='No', primary_key=True)  # Field name made lowercase.
    date = models.DateTimeField(db_column='Date')  # Field name made lowercase.
    frm_dept = models.CharField(max_length=35)
    itemgrp = models.CharField(max_length=35)
    itemname = models.CharField(max_length=35)
    quantity = models.DecimalField(db_column='Quantity', max_digits=18, decimal_places=4)  # Field name made lowercase.
    name = models.CharField(db_column='Name', max_length=25)  # Field name made lowercase.
    altquantity = models.DecimalField(db_column='AltQuantity', max_digits=18, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    altuom = models.CharField(max_length=25, blank=True, null=True)
    companyid = models.SmallIntegerField(db_column='CompanyID')  # Field name made lowercase.
    year = models.SmallIntegerField(db_column='Year')  # Field name made lowercase.
    reqno = models.IntegerField(db_column='reqNo', blank=True, null=True)  # Field name made lowercase.
    reqdate = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'view_gen_stock_Issue'



class TrsGatemodule(models.Model):
    module = models.CharField(db_column='Module', max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS')  # Field name made lowercase.
    qr_code_dtls = models.CharField(db_column='Qr_Code_Dtls', max_length=500, db_collation='SQL_Latin1_General_CP1_CI_AS')  # Field name made lowercase.
    companyid = models.IntegerField(db_column='CompanyID')  # Field name made lowercase.
    year = models.IntegerField(db_column='Year')  # Field name made lowercase.
    no = models.IntegerField(db_column='No')  # Field name made lowercase.
    date = models.DateTimeField(db_column='Date')  # Field name made lowercase.
    jobno = models.CharField(db_column='Jobno', max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    suppliername = models.CharField(db_column='SupplierName', max_length=200, db_collation='SQL_Latin1_General_CP1_CI_AS')  # Field name made lowercase.
    descr = models.CharField(db_column='Descr', max_length=500, db_collation='SQL_Latin1_General_CP1_CI_AS')  # Field name made lowercase.
    rls_bdls = models.IntegerField()
    kg = models.DecimalField(max_digits=18, decimal_places=3)
    mtrs = models.DecimalField(max_digits=18, decimal_places=2)
    print_delivery_date = models.DateTimeField(db_column='Print_Delivery_date', blank=True, null=True)  # Field name made lowercase.
    prepered = models.CharField(max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    fhero = models.CharField(max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    inch_verify_date = models.DateTimeField(blank=True, null=True)
    inch_verify_status = models.BooleanField(blank=True, null=True)
    inch_reject_remakrs = models.TextField(db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    inch_remakrs_date = models.DateTimeField(blank=True, null=True)
    verify = models.CharField(db_column='Verify', max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    vehicle = models.CharField(db_column='Vehicle', max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    driver = models.CharField(db_column='Driver', max_length=150, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    gate_delivery_date = models.DateTimeField(db_column='Gate_Delivery_date', blank=True, null=True)  # Field name made lowercase.
    sl = models.IntegerField(blank=True, null=True)
    without_inch_verify = models.BooleanField()
    without_iv_date = models.DateTimeField(blank=True, null=True)
   

    class Meta:
        managed = False
        db_table = 'Trs_Gatemodule'


class ViewAccinwardVerification(models.Model):
    slno = models.BigIntegerField(db_column='SNo', primary_key=True)  # Field name made lowercase.
    no = models.IntegerField()
    date = models.DateTimeField(db_column='Date')  # Field name made lowercase.
    grp = models.CharField(max_length=35)
    des = models.CharField(max_length=35)
    clr = models.CharField(max_length=50)
    siz = models.CharField(max_length=50)
    name = models.CharField(db_column='Name', max_length=35, blank=True, null=True)  # Field name made lowercase.
    supplierdcno = models.CharField(db_column='SupplierDCNo', max_length=50)  # Field name made lowercase.
    podate = models.DateTimeField(db_column='PODate', blank=True, null=True)  # Field name made lowercase.
    pono = models.IntegerField(db_column='PONo', blank=True, null=True)  # Field name made lowercase.
    poqty = models.DecimalField(db_column='PoQty', max_digits=18, decimal_places=4)  # Field name made lowercase.
    jobno = models.CharField(db_column='JobNo', max_length=50, blank=True, null=True)  # Field name made lowercase.
    items = models.CharField(db_column='Items', max_length=71, blank=True, null=True)  # Field name made lowercase.
    clr_siz = models.CharField(max_length=101)
    quantity = models.DecimalField(db_column='Quantity', max_digits=18, decimal_places=4)  # Field name made lowercase.
    uom = models.CharField(db_column='UOM', max_length=25)  # Field name made lowercase.
    bill_rate = models.DecimalField(db_column='Bill_Rate', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    gst = models.CharField(db_column='GST', max_length=50, blank=True, null=True)  # Field name made lowercase.
    billno = models.CharField(db_column='BillNo', max_length=50, blank=True, null=True)  # Field name made lowercase.
    billdate = models.DateTimeField(db_column='BillDate', blank=True, null=True)  # Field name made lowercase.
    porate = models.DecimalField(max_digits=19, decimal_places=4, blank=True, null=True)
    companyid = models.SmallIntegerField(db_column='CompanyID')  # Field name made lowercase.
    poyear = models.SmallIntegerField(db_column='POYear', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'view_accinward_verification'




class TrsApidtls(models.Model):
    sl = models.AutoField(primary_key=True)
    api = models.CharField(max_length=150, db_collation='SQL_Latin1_General_CP1_CI_AS')
    module = models.CharField(max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS')

    class Meta:
        managed = False
        db_table = 'Trs_APIdtls'



class HerofashionUser(models.Model):
    id = models.BigAutoField(primary_key=True)
    password = models.CharField(max_length=128, db_collation='Latin1_General_CI_AI')
    last_login = models.DateTimeField(blank=True, null=True)
    is_superuser = models.BooleanField()
    username = models.CharField(unique=True, max_length=150, db_collation='Latin1_General_CI_AI')
    first_name = models.CharField(max_length=150, db_collation='Latin1_General_CI_AI')
    last_name = models.CharField(max_length=150, db_collation='Latin1_General_CI_AI')
    email = models.CharField(max_length=254, db_collation='Latin1_General_CI_AI')
    is_staff = models.BooleanField()
    is_active = models.BooleanField()
    date_joined = models.DateTimeField()
    role = models.ForeignKey('herofashion.Role', models.DO_NOTHING, blank=True, null=True)
    default_submenu = models.ForeignKey('herofashion.SubMenu', models.DO_NOTHING, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'herofashion_user'



class Holiday(models.Model):
    dt = models.DateTimeField()
    descr = models.CharField(max_length=150, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    ty = models.CharField(max_length=10, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    id = models.AutoField(primary_key=True)

    class Meta:
        managed = False
        db_table = 'Holiday'


class ModuleMaster(models.Model):
    module_id = models.CharField(max_length=100, primary_key=True)
    module_name = models.CharField(max_length=255)
    description = models.TextField(blank=True, default="")
    path = models.CharField(max_length=255, blank=True, default="")
    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "dc_module_master"
        ordering = ("display_order", "module_name")
        indexes = [
            models.Index(
                fields=("is_active", "display_order"),
                name="module_active_order_idx",
            )
        ]

    def __str__(self):
        return f"{self.module_name} ({self.module_id})"


class RoleModulePermission(models.Model):
    role = models.CharField(max_length=100, db_index=True)

    module = models.ForeignKey(
        ModuleMaster,
        to_field="module_id",
        db_column="module_id",
        on_delete=models.PROTECT,
        related_name="role_permissions",
    )

    is_enabled = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "role_module_permissions"
        constraints = [
            models.UniqueConstraint(
                fields=("role", "module"),
                name="unique_role_module_permission",
            )
        ]

    def __str__(self):
        status = "ON" if self.is_enabled else "OFF"
        return f"{self.role} - {self.module.module_name} ({status})"



    

class Dc_Reciver_Verify(models.Model):
    id = models.AutoField(db_column='id', primary_key=True)
    date = models.DateTimeField(db_column='Date')
    DCNo = models.IntegerField(db_column='DCNo')
    jobno = models.CharField(db_column='JobNo', max_length=50,blank=True, null=True)
    trstype = models.CharField(db_column='TrsType', max_length=50)
    wgt = models.DecimalField(db_column='Wgt',max_digits=18, decimal_places=3,blank=True, null=True)
    mtr = models.DecimalField(db_column='Mtr',max_digits=18,decimal_places=2,blank=True,null=True)
    qty = models.DecimalField(db_column='Qty',max_digits=10,decimal_places=2,blank=True,null=True)
    rolls = models.IntegerField(db_column='Rolls',blank=True,null=True)
    bags = models.CharField(db_column='Bags',max_length=50, blank=True,null=True)
    username = models.IntegerField(db_column='Username')
    latitude = models.DecimalField(db_column='Latitude',max_digits=10,decimal_places=7, blank=True,null=True)
    longitude = models.DecimalField(db_column='Longitude',max_digits=10,decimal_places=7,blank=True,null=True)
    location = models.CharField(db_column='Location',max_length=500,blank=True,null=True)
    concat_location = models.CharField(db_column='Concate_Location', max_length=100, blank=True, null=True)
    receiver_image = models.ImageField(db_column='ReceiverImage',storage=network_storage,upload_to='',blank=True,null=True)
    received_at = models.DateTimeField(db_column='ReceivedAt', auto_now_add=True)
    status = models.BooleanField(db_column='Status', default=False)


    class Meta:
        db_table = 'dc_receiver_verify'

    def __str__(self):
        return (f"DCNo: {self.DCNo},"f"JobNo: {self.jobno},"f"Date: {self.date},"f"TrsType: {self.trstype}")


class DC_inch_Verify_module_pre(models.Model):
    id = models.AutoField(db_column='id', primary_key=True)
    modules = models.CharField(db_column='Modules', max_length=100)
    status = models.BooleanField(db_column='Status', default=False)
    created_at = models.DateTimeField(db_column='CreatedAt', auto_now_add=True)
    updated_at = models.DateTimeField(db_column='UpdatedAt', auto_now=True)

    class Meta:
        db_table = 'dc_inch_verify_module_pre'



class ViewAccBillDetails(models.Model):
    slno = models.BigIntegerField(db_column='SlNo', blank=True, null=True)  # Field name made lowercase.
    name = models.CharField(db_column='Name', max_length=35, blank=True, null=True)  # Field name made lowercase.
    pono = models.IntegerField(db_column='PONo', blank=True, null=True)  # Field name made lowercase.
    pocompanyid = models.SmallIntegerField(db_column='POCompanyID', blank=True, null=True)  # Field name made lowercase.
    poyear = models.SmallIntegerField(db_column='POYear', blank=True, null=True)  # Field name made lowercase.
    billno = models.CharField(db_column='BillNo', max_length=50)  # Field name made lowercase.
    billdate = models.DateTimeField(db_column='BillDate')  # Field name made lowercase.
    gst = models.CharField(db_column='GST', max_length=50)  # Field name made lowercase.
    bpquantity = models.DecimalField(db_column='BPQuantity', max_digits=38, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    billrate = models.DecimalField(db_column='BillRate', max_digits=19, decimal_places=4)  # Field name made lowercase.
    billvalue = models.DecimalField(max_digits=19, decimal_places=4, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'view_acc_bill_details'

class Unit_Campaus_Master(models.Model):
    class Campus(models.TextChoices):
        INSIDE = "Inside", "Inside"
        OUTSIDE = "Outside", "Outside"

    class Floor(models.TextChoices):
        GROUND = "Ground Floor", "Ground Floor"
        FIRST = "First Floor", "First Floor"
        SECOND = "Second Floor", "Second Floor"

    id = models.AutoField(db_column="id", primary_key=True)
    unit_code = models.IntegerField(db_column="Unit_Code", blank=True, null=True)
    unit_name = models.CharField(db_column="Unit_Name", max_length=100)
    campus = models.CharField(
        db_column="Campus_Name",
        max_length=100,
        choices=Campus.choices,
    )
    floor_place = models.CharField(
        db_column="Floor",
        max_length=50,
        choices=Floor.choices,
        blank=True,
        null=True,
    )
    status = models.BooleanField(db_column="Status", default=True)
    created_at = models.DateTimeField(db_column="CreatedAt", auto_now_add=True)
    updated_at = models.DateTimeField(db_column="UpdatedAt", auto_now=True)

    class Meta:
        db_table = "unit_campaus_master"
        constraints = [
            models.UniqueConstraint(
                fields=["unit_code", "campus", "floor_place"],
                name="unique_unit_campus_floor",
            )
        ]

    def __str__(self):
        parts = [self.unit_name, self.campus, self.floor_place]
        return " - ".join(part for part in parts if part)

class MasUnit(models.Model):
    unitcode = models.IntegerField(db_column='Unitcode', primary_key=True)  
    unitname = models.CharField(db_column='UnitName', max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    add1 = models.CharField(db_column='Add1', max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    add2 = models.CharField(db_column='Add2', max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    add3 = models.CharField(db_column='Add3', max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    place = models.CharField(db_column='Place', max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    phone = models.CharField(db_column='Phone', max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    tinno = models.CharField(db_column='Tinno', max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    cstno = models.CharField(max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    shortname = models.CharField(db_column='ShortName', max_length=10, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    login = models.CharField(max_length=1, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    companyid = models.IntegerField(blank=True, null=True)
    faxno = models.CharField(max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    essunit = models.CharField(db_column='Essunit', max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    outsideunit = models.CharField(db_column='OUTSIDEUNIT', max_length=1, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    port = models.CharField(max_length=10, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    ty = models.CharField(max_length=3, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    short = models.CharField(max_length=3, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    dispid = models.IntegerField(blank=True, null=True)
    pe = models.CharField(max_length=1, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    fabgdwn = models.CharField(max_length=10, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    div = models.CharField(max_length=10, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    staff = models.CharField(max_length=1, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'Mas_Unit'

class VueVech(models.Model):
    type = models.IntegerField(db_column='Type')  # Field name made lowercase.
    billno = models.CharField(max_length=50)
    pono = models.IntegerField(db_column='PONo')  # Field name made lowercase.
    monthname = models.CharField(db_column='MonthName', max_length=6, blank=True, null=True)  # Field name made lowercase.
    vouchertype = models.CharField(db_column='VoucherType', max_length=15)  # Field name made lowercase.
    date = models.DateTimeField(blank=True, null=True)
    party = models.CharField(max_length=35, blank=True, null=True)
    purchaseditemsid = models.IntegerField(db_column='PurchasedItemsID', blank=True, null=True)  # Field name made lowercase.
    purchaseditems = models.CharField(db_column='PurchasedItems', max_length=50, blank=True, null=True)  # Field name made lowercase.
    qty = models.DecimalField(db_column='Qty', max_digits=38, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    rate = models.DecimalField(db_column='Rate', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    amount = models.DecimalField(max_digits=38, decimal_places=8, blank=True, null=True)
    companyid = models.SmallIntegerField(db_column='CompanyID')  # Field name made lowercase.
    year = models.SmallIntegerField(db_column='Year')  # Field name made lowercase.
    identityid = models.IntegerField(db_column='IdentityID', blank=True, null=True)  # Field name made lowercase.
    mcno = models.CharField(max_length=70, blank=True, null=True)
    exp = models.CharField(max_length=50, blank=True, null=True)
    des1 = models.CharField(max_length=500, blank=True, null=True)
    itemname = models.CharField(max_length=35)
    grp = models.CharField(max_length=35)
    slno = models.BigIntegerField(blank=True, null=True)
    des = models.CharField(max_length=500, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'vue_vech'

class Msuppliers(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)  # Field name made lowercase.
    name = models.CharField(db_column='Name', unique=True, max_length=35, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    alias = models.CharField(db_column='Alias', unique=True, max_length=15, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    code = models.CharField(db_column='Code', max_length=10, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'mSuppliers'


class Mstaffdtls(models.Model):
    code = models.IntegerField(primary_key=True)
    name = models.CharField(max_length=150, db_collation='Latin1_General_CI_AI', blank=True, null=True)
    dept = models.CharField(max_length=150, db_collation='Latin1_General_CI_AI', blank=True, null=True)
    designation = models.CharField(max_length=150, db_collation='Latin1_General_CI_AI', blank=True, null=True)
    joindt = models.DateTimeField(blank=True, null=True)
    resigndt = models.DateTimeField(blank=True, null=True)
    status = models.CharField(max_length=50, db_collation='Latin1_General_CI_AI', blank=True, null=True)
    mail = models.CharField(max_length=50, db_collation='Latin1_General_CI_AI', blank=True, null=True)
    address = models.CharField(max_length=250, db_collation='Latin1_General_CI_AI', blank=True, null=True)
    dob = models.DateTimeField(blank=True, null=True)
    mobile = models.CharField(max_length=50, db_collation='Latin1_General_CI_AI', blank=True, null=True)
    emccontact = models.CharField(max_length=50, db_collation='Latin1_General_CI_AI', blank=True, null=True)
    gender = models.CharField(max_length=50, db_collation='Latin1_General_CI_AI', blank=True, null=True)
    actdept = models.CharField(max_length=50, db_collation='Latin1_General_CI_AI', blank=True, null=True)
    actcat = models.CharField(max_length=50, db_collation='Latin1_General_CI_AI', blank=True, null=True)
    hod = models.IntegerField(blank=True, null=True)
    contactupdate = models.CharField(max_length=1, db_collation='Latin1_General_CI_AI', blank=True, null=True)
    contactid = models.CharField(max_length=20, db_collation='Latin1_General_CI_AI', blank=True, null=True)
    padd1 = models.CharField(max_length=50, db_collation='Latin1_General_CI_AI', blank=True, null=True)
    padd2 = models.CharField(max_length=50, db_collation='Latin1_General_CI_AI', blank=True, null=True)
    pcity = models.CharField(max_length=50, db_collation='Latin1_General_CI_AI', blank=True, null=True)
    pstate = models.CharField(max_length=50, db_collation='Latin1_General_CI_AI', blank=True, null=True)
    ppincode = models.CharField(max_length=50, db_collation='Latin1_General_CI_AI', blank=True, null=True)
    adob = models.DateTimeField(blank=True, null=True)
    photo_url = models.CharField(max_length=500, db_collation='Latin1_General_CI_AI', blank=True, null=True)
    urlverify = models.CharField(max_length=1, db_collation='Latin1_General_CI_AI', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'mStaffdtls'
