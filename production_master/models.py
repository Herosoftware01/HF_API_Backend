from django.db import models


class Mas_TopBottom(models.Model):
    topbottom_des = models.CharField(max_length=50)
    topbottom_id = models.AutoField(primary_key=True)
    act = models.CharField(max_length=1)
    sl = models.IntegerField(blank=True, null=True)
    ty = models.CharField(db_column='TY', max_length=1,blank=True, null=True)
    created_at = models.DateTimeField()
    
    class Meta:
        db_table = 'Mas_TopBottom'


class MasCat(models.Model):
    catid = models.AutoField(db_column='CatID', primary_key=True)
    category = models.CharField(db_column='Category', max_length=50)
    active = models.CharField(max_length=1,blank=True, null=True)

    class Meta:
        db_table = 'Mas_Cat'

class MasStyle(models.Model):
    styleid = models.AutoField(primary_key=True, db_column='StyleID')
    styledescr = models.CharField(db_column='Styledescr', max_length=50)
    prodid = models.IntegerField(db_column='PRODID')
    rem = models.CharField(max_length=80,blank=True, null=True)

    class Meta:
        db_table = 'Mas_Style'



class MasCategory(models.Model):
    category = models.CharField(db_column='Category', max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    act = models.CharField(db_column='Act', max_length=1, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)  # Field name made lowercase.
    cat_grp = models.CharField(max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    cat_id = models.IntegerField(primary_key=True)
    trims = models.CharField(max_length=3, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    catno = models.CharField(max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    qc = models.CharField(max_length=1, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    catnorpt = models.CharField(max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    mcreq = models.CharField(max_length=3, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    mecom = models.CharField(max_length=3, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    dfmcgrp = models.CharField(max_length=50, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    mccom = models.CharField(max_length=3, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    catno1 = models.IntegerField(blank=True, null=True)
    auditmin = models.DecimalField(max_digits=18, decimal_places=2, blank=True, null=True)
    grp_type = models.CharField(max_length=1, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    c1 = models.CharField(max_length=70, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)
    ty = models.CharField(max_length=1, db_collation='SQL_Latin1_General_CP1_CI_AS', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'Mas_Category'


class ProcessMaster(models.Model):
    id = models.AutoField(primary_key=True)
    processname = models.CharField(max_length=100)
    processtype = models.CharField(max_length=100)
    machine_type = models.CharField(max_length=100)
    thread = models.CharField(max_length=100)
    partname = models.CharField(max_length=100)
    style = models.CharField(max_length=100)
    category = models.CharField(max_length=100)
    normal=models.BooleanField(default=False)
    yd=models.BooleanField(default=False)
    sf=models.BooleanField(default=False)
    created_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        db_table = 'Process_Master'

class ProcessMasterdata(models.Model):
    id = models.AutoField(primary_key=True)
    master_id = models.ForeignKey( ProcessMaster, on_delete=models.CASCADE)
    process_description = models.CharField(max_length=100)
    n_sam=models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    n_cm=models.IntegerField(blank=True, null=True)
    yd_sam=models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    yd_cm=models.IntegerField(blank=True, null=True)
    sf_sam=models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    sf_cm=models.IntegerField(blank=True, null=True)

    class Meta:
        db_table = 'Process_Masterdata'

class Out_Supplier(models.Model):
    id = models.AutoField(primary_key=True)
    supplier_name = models.CharField(max_length=100)
    supplier_address = models.TextField()
    supplier_contact = models.CharField(max_length=100, blank=True, null=True)
    supplier_email = models.EmailField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'Out_Supplier'
