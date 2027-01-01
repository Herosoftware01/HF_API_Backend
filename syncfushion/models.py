from django.db import models
from django.conf import settings  # <-- important

class GridSetting(models.Model):
    name = models.CharField(max_length=255)
    data = models.JSONField()
    user = models.CharField(max_length=50)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,  # <-- dynamic reference
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
    

class DiWasg(models.Model):
    asgby_code = models.CharField(db_column='ASGBY_CODE', max_length=50, blank=True, null=True)
    asgby_name = models.CharField(db_column='ASGBY_NAME', max_length=100, primary_key=True)
    asgdt = models.DateTimeField(db_column='ASGDT', blank=True, null=True)
    issued_for = models.CharField(db_column='ISSUED_FOR', max_length=15, blank=True, null=True)
    wrkdtls = models.CharField(db_column='WRKDTLS', max_length=1550, blank=True, null=True)
    wrkreqdt = models.DateTimeField(db_column='WRKREQDT', blank=True, null=True)
    entryno = models.IntegerField(db_column='ENTRYNO', blank=True, null=True)
    worktype = models.CharField(db_column='WorkType', max_length=20, blank=True, null=True)
    worktype1 = models.CharField(db_column='workType1', max_length=20, blank=True, null=True)
    jobno = models.CharField(max_length=1550, blank=True, null=True)
    party = models.CharField(max_length=1550, blank=True, null=True)
    status = models.CharField(max_length=1, blank=True, null=True)
    field_empcode = models.CharField(db_column='_empcode', max_length=100, blank=True, null=True)
    field_empname = models.CharField(db_column='_empname', max_length=200, blank=True, null=True)
    wrk1 = models.CharField(max_length=500, blank=True, null=True)
    wrk2 = models.CharField(max_length=50, blank=True, null=True)
    wrk3 = models.CharField(max_length=50, blank=True, null=True)
    wrk4 = models.CharField(max_length=50, blank=True, null=True)
    wrk5 = models.CharField(max_length=50, blank=True, null=True)
    rep1 = models.CharField(max_length=500, blank=True, null=True)
    rep2 = models.CharField(max_length=50, blank=True, null=True)
    rep3 = models.CharField(max_length=50, blank=True, null=True)
    rep4 = models.CharField(max_length=50, blank=True, null=True)
    rep5 = models.CharField(max_length=50, blank=True, null=True)
    wrkcat = models.CharField(db_column='Wrkcat', max_length=50, blank=True, null=True)
    wrkentbycd = models.IntegerField(db_column='WrkEntBycd', blank=True, null=True)
    wrkentbynam = models.CharField(db_column='WrkEntBynam', max_length=70, blank=True, null=True)
    attachment = models.CharField(db_column='Attachment', max_length=1550, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'di_Wasg'

class DiWasg_img(models.Model):
    asgby_code = models.CharField(db_column='ASGBY_CODE', max_length=50, blank=True, null=True)
    asgby_name = models.CharField(db_column='ASGBY_NAME', max_length=100, primary_key=True)
    asgdt = models.DateTimeField(db_column='ASGDT', blank=True, null=True)
    issued_for = models.CharField(db_column='ISSUED_FOR', max_length=15, blank=True, null=True)
    wrkdtls = models.CharField(db_column='WRKDTLS', max_length=1550, blank=True, null=True)
    wrkreqdt = models.DateTimeField(db_column='WRKREQDT', blank=True, null=True)
    entryno = models.IntegerField(db_column='ENTRYNO', blank=True, null=True)
    worktype = models.CharField(db_column='WorkType', max_length=20, blank=True, null=True)
    worktype1 = models.CharField(db_column='workType1', max_length=20, blank=True, null=True)
    jobno = models.CharField(max_length=1550, blank=True, null=True)
    party = models.CharField(max_length=1550, blank=True, null=True)
    status = models.CharField(max_length=1, blank=True, null=True)
    field_empcode = models.CharField(db_column='_empcode', max_length=100, blank=True, null=True)
    field_empname = models.CharField(db_column='_empname', max_length=200, blank=True, null=True)
    wrk1 = models.CharField(max_length=500, blank=True, null=True)
    wrk2 = models.CharField(max_length=50, blank=True, null=True)
    wrk3 = models.CharField(max_length=50, blank=True, null=True)
    wrk4 = models.CharField(max_length=50, blank=True, null=True)
    wrk5 = models.CharField(max_length=50, blank=True, null=True)
    rep1 = models.CharField(max_length=500, blank=True, null=True)
    rep2 = models.CharField(max_length=50, blank=True, null=True)
    rep3 = models.CharField(max_length=50, blank=True, null=True)
    rep4 = models.CharField(max_length=50, blank=True, null=True)
    rep5 = models.CharField(max_length=50, blank=True, null=True)
    wrkcat = models.CharField(db_column='Wrkcat', max_length=50, blank=True, null=True)
    wrkentbycd = models.IntegerField(db_column='WrkEntBycd', blank=True, null=True)
    wrkentbynam = models.CharField(db_column='WrkEntBynam', max_length=70, blank=True, null=True)
    attachment = models.CharField(db_column='Attachment', max_length=1550, blank=True, null=True)
    photo_url= models.CharField(db_column='photo_url', max_length=1550, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'dI_Wasg_img'


    
class TrsMaildtls(models.Model):
    sl = models.AutoField(db_column='Sl', primary_key=True)
    dt = models.DateTimeField(db_column='Dt')
    ordid = models.CharField(db_column='OrdID', max_length=50, db_collation='Latin1_General_CI_AI')
    mail_content = models.CharField(db_column='Mail_Content', max_length=750, db_collation='Latin1_General_CI_AI')

    class Meta:
        managed = False
        db_table = 'Trs_Maildtls'


class SyncfushionKanban(models.Model):
    Id = models.AutoField(db_column='Id', primary_key=True)
    Title = models.CharField(db_column='Title', max_length=255)  
    Status = models.CharField(db_column='Status', max_length=50)  
    Description = models.TextField(db_column='Description',  blank=True, null=True)  
    Type = models.CharField(db_column='Type', max_length=50, blank=True, null=True)  
    Priority = models.CharField(db_column='Priority', max_length=20, blank=True, null=True)  
    Tags = models.CharField(db_column='Tags', max_length=255, blank=True, null=True)  
    Estimate = models.DecimalField(db_column='Estimate', max_digits=5, decimal_places=2, blank=True, null=True)  
    Assignee = models.CharField(db_column='Assignee', max_length=100, blank=True, null=True)  
    Rankid = models.IntegerField(db_column='RankId', blank=True, null=True)  
    Reporter = models.CharField(db_column='Reporter', max_length=100,  blank=True, null=True)  

    class Meta:
        managed = False
        db_table = 'syncfushion_kanban'

class SyncfusionGantt(models.Model):
    taskid = models.IntegerField(db_column='TaskId', primary_key=True) 
    taskname = models.CharField(db_column='TaskName', max_length=255, blank=True, null=True) 
    startdate = models.DateField(db_column='StartDate', blank=True, null=True) 
    enddate = models.DateField(db_column='EndDate', blank=True, null=True) 
    progress = models.IntegerField(db_column='Progress', blank=True, null=True) 
    status = models.CharField(db_column='Status', max_length=100, blank=True, null=True) 
    priority = models.CharField(db_column='Priority', max_length=50, blank=True, null=True) 
    assignee = models.CharField(db_column='Assignee', max_length=150, blank=True, null=True) 
    resourcesimage = models.TextField(db_column='resourcesImage', blank=True, null=True) 
    department = models.CharField(db_column='Department', max_length=100, blank=True, null=True) 
    predecessor = models.CharField(db_column='Predecessor', max_length=50, blank=True, null=True) 
    parentid = models.IntegerField(db_column='ParentId', blank=True, null=True) 

    class Meta:
        managed = False
        db_table = 'syncfusion_gantt'

    def __str__(self):
        return f"{self.taskid} - {self.taskname}"
    
class BlockEditor(models.Model):
    id = models.BigAutoField(primary_key=True)
    name = models.CharField(max_length=50, help_text="Name of the block template")
    blocks = models.JSONField(default=list, help_text="JSON blocks from block editor")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'syncfusion_blockeditor'
        ordering = ['-updated_at']

    def __str__(self):
        return f"Block Template - {self.name}"
    
class FashionrResult(models.Model):
    slno = models.AutoField(primary_key=True)
    title = models.CharField(max_length=255)
    result = models.JSONField(default=list)
    created_datetime = models.DateTimeField(blank=True, null=True)
    jobno = models.CharField(max_length=100, unique=True)

    class Meta:
        managed = False
        db_table = 'Fashionr_result'

class ViewAccinwpend(models.Model):
    o_styledesc = models.CharField(max_length=50, blank=True, null=True)
    poduedtfollow = models.CharField(db_column='poDuedtfollow', max_length=12)
    orddtfollow = models.CharField(db_column='ordDtfollow', max_length=11)
    img = models.CharField(max_length=450, blank=True, null=True)
    slno = models.BigIntegerField(primary_key=True)
    merch = models.CharField(max_length=35, blank=True, null=True)
    orderno = models.CharField(max_length=50, blank=True, null=True)
    no = models.IntegerField(db_column='NO')
    date = models.DateTimeField(db_column='DATE')
    duedate = models.DateTimeField(blank=True, null=True)
    dueday = models.IntegerField(db_column='Dueday', blank=True, null=True)
    orderdt = models.DateField(blank=True, null=True)
    ordremday = models.IntegerField(blank=True, null=True)
    name = models.CharField(max_length=35, blank=True, null=True)
    completed = models.SmallIntegerField()
    ag = models.CharField(max_length=35)
    an = models.CharField(max_length=35)
    sz = models.CharField(max_length=4000, blank=True, null=True)
    item = models.CharField(max_length=122, blank=True, null=True)
    quantity = models.DecimalField(max_digits=38, decimal_places=4, blank=True, null=True)
    inwqty = models.DecimalField(max_digits=38, decimal_places=4, blank=True, null=True)
    uom = models.CharField(max_length=25)
    phone = models.CharField(max_length=101, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'view_accinwpend'

class ViewCutBalpend(models.Model):
    slno = models.BigIntegerField(primary_key=True)
    itemno = models.SmallIntegerField(db_column='ItemNo')
    ordno = models.CharField(max_length=50, blank=True, null=True)
    o_finaldelvdate = models.DateTimeField(db_column='o_FinalDelvdate', blank=True, null=True)
    sl = models.IntegerField(blank=True, null=True)
    topbottom_des = models.CharField(db_column='TopBottom_des', max_length=50, blank=True, null=True)
    tbimg = models.CharField(max_length=1550, blank=True, null=True)
    clr = models.CharField(max_length=50, blank=True, null=True)
    siz = models.CharField(max_length=50, blank=True, null=True)
    order_qty = models.IntegerField(blank=True, null=True)
    rejection_qty = models.IntegerField(blank=True, null=True)
    required_qty = models.IntegerField(db_column='Required_Qty', blank=True, null=True)
    remdays = models.IntegerField(blank=True, null=True)
    risk = models.CharField(db_column='Risk', max_length=6)
    plan_qty = models.IntegerField(db_column='Plan_Qty', blank=True, null=True)
    planbal_pcs = models.IntegerField(db_column='PlanBal_Pcs', blank=True, null=True)
    plan_bal_pers = models.DecimalField(db_column='Plan_Bal_pers', max_digits=18, decimal_places=2, blank=True, null=True)
    actual_cut_qty = models.IntegerField(db_column='Actual_Cut_Qty', blank=True, null=True)
    cut_pend = models.IntegerField(db_column='Cut_Pend', blank=True, null=True)
    cutbal_pcs = models.IntegerField(db_column='CutBal_Pcs', blank=True, null=True)
    hand_cutting = models.IntegerField(db_column='Hand_Cutting', blank=True, null=True)
    cutting_bal_pers = models.DecimalField(db_column='Cutting_Bal_pers', max_digits=18, decimal_places=2, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'view_cut_balpend'

class ViewAccessoryDel(models.Model):
    sl = models.IntegerField(primary_key=True)
    jobno = models.CharField(max_length=50)
    img = models.CharField(max_length=539, blank=True, null=True)
    clrcombo = models.CharField(max_length=150, blank=True, null=True)
    pono = models.IntegerField()
    posupplier = models.CharField(max_length=80)
    podate = models.CharField(max_length=50)
    podue = models.CharField(max_length=50)
    acc_item = models.CharField(db_column='Acc_Item', max_length=80)
    clr_siz = models.CharField(max_length=80)
    poqty = models.DecimalField(max_digits=18, decimal_places=2)
    uom = models.CharField(max_length=50)
    inwarddate = models.CharField(max_length=50)
    fddate = models.DateTimeField(blank=True, null=True)
    age = models.IntegerField()
    inwardqty = models.DecimalField(max_digits=18, decimal_places=2)
    inwpendqty = models.DecimalField(max_digits=18, decimal_places=2)
    inwdiffqty = models.DecimalField(max_digits=18, decimal_places=2)
    issueunit = models.CharField(max_length=80)
    issuedt = models.CharField(max_length=50)
    delqty = models.DecimalField(max_digits=18, decimal_places=2)
    ret = models.DecimalField(max_digits=18, decimal_places=2)
    storestock = models.DecimalField(max_digits=18, decimal_places=2)
    status = models.CharField(max_length=13)
    retmark = models.CharField(max_length=80)
    
    class Meta:
        managed = False
        db_table = 'view_accessory_del'

class TmpQms(models.Model):
    sl = models.IntegerField(primary_key=True)
    jobno = models.CharField(max_length=50)
    pono = models.IntegerField()
    acc_item = models.CharField(db_column='Acc_Item', max_length=80)
    clr_siz = models.CharField(max_length=80)
    retmark = models.CharField(max_length=80)

    class Meta:
        managed = False
        db_table = 'Tmp_Qms'

class ViewAccpopending(models.Model):
    slno = models.BigIntegerField(db_column='Slno', primary_key=True)
    pers = models.DecimalField(db_column='Pers', max_digits=38, decimal_places=6, blank=True, null=True)
    orderno = models.CharField(db_column='OrderNo', max_length=50)
    trsqty = models.DecimalField(db_column='TrsQty', max_digits=38, decimal_places=4)
    date = models.DateTimeField(db_column='Date', blank=True, null=True)
    accessorygroupid = models.IntegerField(db_column='AccessoryGroupID')
    accessoryid = models.IntegerField(db_column='AccessoryID')
    colourid = models.IntegerField(db_column='ColourID')
    accesizeid = models.IntegerField(db_column='AcceSizeID')
    ordersizeid = models.IntegerField(db_column='OrderSizeID')
    grp = models.CharField(db_column='Grp', max_length=35)
    des = models.CharField(db_column='Des', max_length=35)
    merch = models.CharField(db_column='merch', max_length=35)
    clr = models.CharField(db_column='Clr', max_length=50)
    itemsiz = models.CharField(db_column='ItemSiz', max_length=50)
    ordsiz = models.CharField(db_column='OrdSiz', max_length=35)
    quantity = models.DecimalField(db_column='Quantity', max_digits=18, decimal_places=4)
    uom = models.CharField(db_column='UOM', max_length=25)
    supplier = models.CharField(db_column='Supplier', max_length=35)
    phone1 = models.CharField(db_column='Phone1', max_length=50)
    contactperson = models.CharField(db_column='ContactPerson', max_length=35)
    ratekg = models.DecimalField(db_column='RateKG', max_digits=19, decimal_places=4)
    poqty = models.DecimalField(db_column='POQty', max_digits=38, decimal_places=4)
    altquantity = models.DecimalField(db_column='AltQuantity', max_digits=18, decimal_places=4)
    balpoqty = models.DecimalField(db_column='BalPoQty', max_digits=38, decimal_places=4, blank=True, null=True)
    altuom = models.CharField(db_column='AltUOM', max_length=25)
    img = models.CharField(max_length=450, blank=True, null=True)
    ratealt = models.DecimalField(db_column='RateALT', max_digits=19, decimal_places=4)
    unit = models.CharField(max_length=50, blank=True, null=True)
    fdelvdate = models.DateTimeField(db_column='o_FinalDelvdate', blank=True, null=True)
    ag = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'view_accpopending'

class OrderImages(models.Model):
    jobno = models.CharField(max_length=50, primary_key=True)
    part = models.CharField(max_length=70, blank=True, null=True)
    clr = models.CharField(max_length=70, blank=True, null=True)
    c1_rgb = models.CharField(max_length=15, blank=True, null=True)
    c2_rgb = models.CharField(max_length=15, blank=True, null=True)
    c3_rgb = models.CharField(max_length=15, blank=True, null=True)
    c4_rgb = models.CharField(max_length=15, blank=True, null=True)
    c5_rgb = models.CharField(max_length=15, blank=True, null=True)
    tb_img = models.CharField(max_length=1550, blank=True, null=True)
    topbot_img = models.CharField(max_length=1550, blank=True, null=True)
    mes_img = models.CharField(max_length=1550, blank=True, null=True)
    set_img = models.CharField(max_length=1550, blank=True, null=True)
    aop_img = models.CharField(max_length=1550, blank=True, null=True)
    prn_img = models.CharField(max_length=250, blank=True, null=True)
    plt_img = models.CharField(max_length=250, blank=True, null=True)
    ind_img = models.CharField(max_length=1550, blank=True, null=True)
    rgb = models.CharField(max_length=15, blank=True, null=True)
    colour = models.CharField(max_length=50, blank=True, null=True)
    red = models.IntegerField(db_column='Red', blank=True, null=True)
    green = models.IntegerField(db_column='Green', blank=True, null=True) 
    blue = models.IntegerField(db_column='Blue', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'Order_Images'

class VueYarnPurchaseBalance(models.Model):
    orderno = models.CharField(db_column='OrderNo', max_length=50)
    yarnid = models.IntegerField(db_column='YarnID', primary_key=True)
    yarn_name = models.CharField(db_column='Yarn Name', max_length=35)
    colourid = models.IntegerField(db_column='ColourID')
    colourname = models.CharField(db_column='ColourName', max_length=50)
    reqd = models.DecimalField(db_column='Reqd', max_digits=38, decimal_places=4, blank=True, null=True)
    pokgs = models.DecimalField(max_digits=38, decimal_places=4)
    reckgs = models.DecimalField(max_digits=38, decimal_places=4)
    trs = models.DecimalField(max_digits=38, decimal_places=4)
    pobalance = models.DecimalField(db_column='POBalance', max_digits=38, decimal_places=4, blank=True, null=True)
    pobalance_per = models.DecimalField(db_column='POBalance_Per', max_digits=18, decimal_places=2, blank=True, null=True)
    recdbalance = models.DecimalField(db_column='RecDBalance', max_digits=38, decimal_places=4, blank=True, null=True)
    recdbalance_per = models.DecimalField(db_column='RecDBalance_Per', max_digits=18, decimal_places=2, blank=True, null=True)
    millname = models.CharField(db_column='MillName', max_length=35)
    suppliername = models.CharField(db_column='SupplierName', max_length=35)
    pono = models.IntegerField(db_column='PONO')

    class Meta:
        managed = False
        db_table = 'vue_yarn_purchase_balance'

class VueFabricprsPending(models.Model):
    orderno = models.CharField(db_column='OrderNo', max_length=50, primary_key=True)
    process = models.CharField(db_column='Process', max_length=35, blank=True, null=True)
    fabric = models.CharField(db_column='Fabric', max_length=35, blank=True, null=True)
    colour = models.CharField(db_column='Colour', max_length=50, blank=True, null=True)
    progwgt = models.DecimalField(db_column='ProgWgt', max_digits=38, decimal_places=4)
    delwgt = models.DecimalField(db_column='DelWgt', max_digits=38, decimal_places=4)
    recwgt = models.DecimalField(db_column='RecWgt', max_digits=38, decimal_places=4)
    rtwgt = models.DecimalField(db_column='RtWgt', max_digits=38, decimal_places=4)
    delbal = models.DecimalField(db_column='DelBal', max_digits=38, decimal_places=4, blank=True, null=True)
    delbalper = models.DecimalField(db_column='DelBalPer', max_digits=18, decimal_places=2, blank=True, null=True)
    recbal = models.DecimalField(db_column='RecBal', max_digits=38, decimal_places=4, blank=True, null=True)
    recbalper = models.DecimalField(db_column='RecBalPer', max_digits=18, decimal_places=2, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'vue_fabricprs_pending'

class VueKnittingPendingSummary(models.Model):
    orderno = models.CharField(db_column='OrderNo', max_length=50, primary_key=True)
    fabname = models.CharField(db_column='FabName', max_length=35)
    colours = models.CharField(db_column='Colours', max_length=50)
    dia = models.CharField(max_length=35)
    wgt = models.DecimalField(db_column='Wgt', max_digits=38, decimal_places=4, blank=True, null=True)
    prgwgt = models.DecimalField(db_column='PrgWgt', max_digits=38, decimal_places=4, blank=True, null=True)
    recwgt = models.DecimalField(db_column='RecWgt', max_digits=38, decimal_places=4, blank=True, null=True)
    trswgt = models.IntegerField(db_column='TrsWgt', blank=True, null=True)
    prgpend = models.DecimalField(db_column='PrgPend', max_digits=38, decimal_places=4, blank=True, null=True)
    prgpendper = models.DecimalField(db_column='PrgPendPer', max_digits=18, decimal_places=2, blank=True, null=True)
    recpend = models.DecimalField(db_column='RecPend', max_digits=38, decimal_places=4, blank=True, null=True)
    recpendper = models.DecimalField(db_column='RecPendPer', max_digits=18, decimal_places=2, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'vue_knitting_pending_summary'

class VueFabricpodSummary(models.Model):
    orderno = models.CharField(db_column='OrderNo', max_length=50, primary_key=True)
    fabric = models.CharField(db_column='Fabric', max_length=35, blank=True, null=True)
    colour = models.CharField(db_column='Colour', max_length=50, blank=True, null=True)
    dia = models.CharField(db_column='Dia', max_length=35, blank=True, null=True)
    reqdkg = models.DecimalField(db_column='ReqDKg', max_digits=38, decimal_places=4, blank=True, null=True)
    powgt = models.DecimalField(db_column='POWgt', max_digits=38, decimal_places=4, blank=True, null=True)
    recdwgt = models.DecimalField(db_column='RecdWgt', max_digits=38, decimal_places=4, blank=True, null=True)
    trswgt = models.DecimalField(db_column='TrsWgt', max_digits=38, decimal_places=4, blank=True, null=True)
    balpowgt = models.DecimalField(db_column='BalPOWgt', max_digits=38, decimal_places=4, blank=True, null=True)
    balrecdwgt = models.DecimalField(db_column='BalRecdWgt', max_digits=38, decimal_places=4, blank=True, null=True)
    balpowgtper = models.DecimalField(db_column='BalPOWgtPer', max_digits=18, decimal_places=2, blank=True, null=True)
    balrecdwgtper = models.DecimalField(db_column='BalRecdWgtPer', max_digits=18, decimal_places=2, blank=True, null=True)
    reqdqty = models.DecimalField(db_column='ReqDQty', max_digits=38, decimal_places=4, blank=True, null=True)
    poqty = models.DecimalField(db_column='POQty', max_digits=38, decimal_places=4, blank=True, null=True)
    recdqty = models.DecimalField(db_column='RecdQty', max_digits=38, decimal_places=4, blank=True, null=True)
    trsqty = models.DecimalField(db_column='TrsQty', max_digits=38, decimal_places=4, blank=True, null=True)
    balpoqty = models.DecimalField(db_column='BalPOQty', max_digits=38, decimal_places=4, blank=True, null=True)
    balrecdqty = models.DecimalField(db_column='BalRecdQty', max_digits=38, decimal_places=4, blank=True, null=True)
    balpoqtyper = models.DecimalField(db_column='BalPOQtyPer', max_digits=18, decimal_places=2, blank=True, null=True)
    balrecdqtyper = models.DecimalField(db_column='BalRecdQtyPer', max_digits=18, decimal_places=2, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'vue_fabricpod_summary'

class VueKnittingOutstanding(models.Model):
    supplierid = models.IntegerField(db_column='SupplierID')
    orderno = models.CharField(db_column='OrderNo', max_length=50, primary_key=True)
    suppliername = models.CharField(db_column='SupplierName', max_length=35, blank=True, null=True)
    yarnname = models.CharField(db_column='YarnName', max_length=35)
    clrname = models.CharField(db_column='ClrName', max_length=50)
    kg = models.DecimalField(db_column='KG', max_digits=18, decimal_places=2, blank=True, null=True)
    totalkg = models.DecimalField(db_column='TotalKG', max_digits=18, decimal_places=2, blank=True, null=True)
    rate = models.DecimalField(db_column='Rate', max_digits=18, decimal_places=2, blank=True, null=True)
    amount = models.DecimalField(db_column='Amount', max_digits=18, decimal_places=2, blank=True, null=True)
    lastdeliverydate = models.DateTimeField(db_column='LastDeliveryDate', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'vue_knitting_outstanding'   

class VueFabricOutstanding(models.Model):
    year = models.SmallIntegerField(db_column='Year')
    no = models.IntegerField(db_column='No')
    date = models.DateTimeField(db_column='Date')
    noofdays = models.IntegerField(db_column='NoOfDays', blank=True, null=True)
    partyname = models.CharField(db_column='PartyName', max_length=35, blank=True, null=True)
    orderno = models.CharField(db_column='OrderNo', max_length=50, primary_key=True)
    process_description = models.CharField(db_column='Process_Description', max_length=35)
    colour = models.CharField(db_column='Colour', max_length=50, blank=True, null=True)
    lotno = models.SmallIntegerField(db_column='LotNo', blank=True, null=True)
    rolls = models.IntegerField(db_column='Rolls', blank=True, null=True)
    weight = models.DecimalField(db_column='Weight', max_digits=38, decimal_places=4, blank=True, null=True)
    rrls = models.IntegerField(db_column='RRls')
    rwgt = models.DecimalField(db_column='RWgt', max_digits=38, decimal_places=4)
    rqty = models.DecimalField(db_column='RQty', max_digits=38, decimal_places=4)
    rtrls = models.IntegerField(db_column='RTRls')
    rtwgt = models.DecimalField(db_column='RTWgt', max_digits=38, decimal_places=4)
    rtqty = models.DecimalField(db_column='RTQty', max_digits=38, decimal_places=4)
    balkg = models.DecimalField(db_column='BalKg', max_digits=38, decimal_places=4, blank=True, null=True)
    balroll = models.IntegerField(db_column='BalRoll', blank=True, null=True)
    balkg_per = models.DecimalField(db_column='BalKg_Per', max_digits=10, decimal_places=2, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'vue_Fabric_Outstanding'

class YarnStockSummary(models.Model):
    orderno = models.CharField(db_column='OrderNo', max_length=50, primary_key=True)
    yarnname = models.CharField(db_column='YarnName', max_length=35, blank=True, null=True)
    colourname = models.CharField(db_column='ColourName', max_length=50, blank=True, null=True)
    millname = models.CharField(db_column='MillName', max_length=35, blank=True, null=True)
    kg = models.DecimalField(db_column='KG', max_digits=38, decimal_places=4, blank=True, null=True)
    dt = models.DateTimeField(db_column='DT', blank=True, null=True)
    stockdays = models.IntegerField(db_column='StockDays', blank=True, null=True)
    rate = models.DecimalField(db_column='Rate', max_digits=18, decimal_places=2, blank=True, null=True)
    amount = models.DecimalField(db_column='Amount', max_digits=18, decimal_places=2, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'vue_Orderwise_Yarn_Stock_Summary'

class CoraStockRunning(models.Model):
    orderno = models.CharField(db_column='OrderNo', max_length=50, primary_key=True)
    fabric = models.CharField(db_column='Fabric', max_length=35)
    colour = models.CharField(db_column='Colour', max_length=50)
    dia = models.CharField(db_column='Dia', max_length=35)
    gsm = models.SmallIntegerField(db_column='GSM', blank=True, null=True)
    rolls = models.IntegerField(db_column='Rolls', blank=True, null=True)
    kgs = models.DecimalField(db_column='Kgs', max_digits=38, decimal_places=4, blank=True, null=True)
    dt = models.DateTimeField(db_column='Dt', blank=True, null=True)
    stockdays = models.IntegerField(db_column='StockDays', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'vue_Cora_Stock_Running'