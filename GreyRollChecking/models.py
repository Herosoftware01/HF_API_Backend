from django.db import models
from django.core.files.storage import FileSystemStorage
from django.conf import settings
import os, re

class EmpDetails(models.Model):
    sl = models.AutoField(primary_key=True)
    machine_id = models.CharField(max_length=5, db_column='Machine_ID', blank=True, null=True)
    c_code = models.CharField(max_length=10, db_column='Checker_Code', blank=True, null=True)
    c_name = models.CharField(max_length=50, db_column='Checker_Name', blank=True, null=True)
    h_code = models.CharField(max_length=10, db_column='Helper_Code', blank=True, null=True)
    h_name = models.CharField(max_length=50, db_column='Helper_Name', blank=True, null=True)
    date =  models.DateTimeField(auto_now_add = True, db_column = 'CreatedDate')

class CoraRollcheck(models.Model):
    trn = models.CharField(db_column='Trn', max_length=1)
    jobno = models.CharField(db_column='JobNo', max_length=50,primary_key=True)
    company = models.CharField(db_column='Company', max_length=11)
    year = models.IntegerField(db_column='Year')
    pono = models.IntegerField(db_column='Pono')
    pdcref = models.CharField(db_column='Pdcref', max_length=50)
    supplier = models.CharField(db_column='Supplier', max_length=35, blank=True, null=True)
    fabricdescription = models.CharField(db_column='FabricDescription', max_length=35, blank=True, null=True)
    colour = models.CharField(db_column='Colour', max_length=50, blank=True, null=True)
    dia = models.CharField(db_column='Dia', max_length=35, blank=True, null=True)
    gsm = models.IntegerField()
    rlno = models.CharField(max_length=20)
    ll = models.CharField(max_length=50, blank=True, null=True)
    weight = models.DecimalField(db_column='Weight', max_digits=18, decimal_places=3)
    mills = models.CharField(db_column='Mills', max_length=35, blank=True, null=True)
    img = models.CharField(db_column='filnam', max_length=50, blank=True, null=True)
    
    class Meta:
        managed = False
        db_table = 'cora_RollCheck'

class Details(models.Model):
    sl = models.AutoField(primary_key=True)
    date =  models.DateTimeField(auto_now_add = True)
    
    empid_checker = models.IntegerField(blank=True, null=True)
    checker_name = models.CharField(max_length=50, blank=True, null=True)
    empid_helper = models.IntegerField(blank=True, null=True)
    helper_name = models.CharField(max_length=50, blank=True, null=True)

    mach_id = models.CharField(max_length=5,blank=True, null=True) 
    rlno = models.CharField(max_length=20)
    jobno = models.CharField(max_length=10, blank=True, null=True)
    a_dia = models.CharField(max_length=10, blank=True, null=True)
    g_gsm = models.CharField(max_length=20, blank=True, null=True)
    remark = models.CharField(max_length=200, blank=True, null=True)

    timer = models.CharField(db_column='Timer',max_length=50, blank=True, null=True) 
    submit = models.BooleanField(default=False)
    submit_date =  models.DateTimeField(blank=True, null=True)
    tpoints = models.IntegerField(blank=True, null=True)
    grade = models.CharField(max_length=1, blank=True, null=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['rlno', 'jobno'],
                name='unique_rlno_jobno'
            )
        ]

def coraroll_checking_image_filename(instance, filename):
    ext = os.path.splitext(filename)[1].lower()

    rlno = re.sub(r'[^a-zA-Z0-9_-]', '_', instance.checking_detail.rlno or '')

    count = Image.objects.filter(
        checking_detail=instance.checking_detail
    ).count() + 1

    return f"{rlno}_img{count}{ext}"

coraroll_checking_image_storage = FileSystemStorage(
    location=settings.CORAROLL_CHECKING_IMAGES_ROOT,
    base_url=settings.CORAROLL_CHECKING_IMAGES_URL
)

class Image(models.Model):
    sl = models.AutoField(primary_key=True)
    checking_detail = models.ForeignKey(Details, on_delete=models.CASCADE, related_name="images", db_column='checking_detail_id', blank=True, null=True)
    image = models.ImageField(upload_to=coraroll_checking_image_filename, storage=coraroll_checking_image_storage, blank=True, null=True)


class Defect(models.Model):
    sl = models.AutoField(primary_key=True)
    checking_detail = models.ForeignKey(Details, on_delete=models.CASCADE, related_name="defects", db_column='checking_detail_id', blank=True, null=True)
    defectcode = models.CharField(max_length=30)
    defectname = models.CharField(max_length=100)
    points = models.IntegerField(blank=True, null=True)
    inches = models.IntegerField(blank=True, null=True)
    holes = models.IntegerField(blank=True, null=True)
    counts = models.IntegerField(blank=True, null=True)
    meter= models.DecimalField(max_digits=18, decimal_places=2, blank=True, null=True)
    tcounts = models.IntegerField(blank=True, null=True)
    tpoints = models.IntegerField(blank=True, null=True)
    entrytype = models.CharField(max_length=30, blank=True, null=True)
    date = models.DateTimeField(auto_now_add=True)
