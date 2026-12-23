
from django.db import models

class Rework(models.Model):
    id = models.AutoField(primary_key=True)
    jobno = models.CharField(max_length=30)
    product = models.CharField(max_length=30)
    colour = models.CharField(max_length=100)
    finalchecker = models.CharField(max_length=100)
    totalpcs = models.IntegerField()
    unit = models.CharField(max_length=20)
    date= models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

class Rework_Defect(models.Model):
    checking = models.ForeignKey( Rework, on_delete=models.PROTECT, related_name="defects")
    codeno = models.CharField(max_length=50)
    defectserial = models.CharField(max_length=5)
    nospcs = models.IntegerField()

class ViewUnitCutqtyClr(models.Model):
    myr = models.CharField(max_length=8, blank=True, null=True)
    jobno = models.CharField(db_column='JobNo', max_length=50, primary_key=True)
    unit = models.CharField(db_column='UnitName', max_length=50, blank=True, null=True)
    topbottom = models.CharField(db_column='TopBottom_des', max_length=50, blank=True, null=True)
    colour = models.CharField(db_column='comboclr', max_length=50, blank=True, null=True)
    pc = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'view_unit_cutqty_clr'

class Rejection(models.Model):
    id = models.AutoField(primary_key=True)
    jobno = models.CharField(max_length=30)
    product = models.CharField(max_length=30)
    colour = models.CharField(max_length=100)
    finalchecker = models.CharField(max_length=100)
    totalpcs = models.IntegerField()
    unit = models.CharField(max_length=20)
    date= models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

class Rejection_Defect(models.Model):
    checking = models.ForeignKey( Rejection, on_delete=models.PROTECT, related_name="rejections")
    codeno = models.CharField(max_length=50)
    defectserial = models.CharField(max_length=5)
    nospcs = models.IntegerField()