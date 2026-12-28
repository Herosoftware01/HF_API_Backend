# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = False` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.db import models


class VueAccPodetails(models.Model):
    rowno = models.BigIntegerField(db_column='RowNo', blank=True, null=True)  # Field name made lowercase.
    companyid = models.SmallIntegerField(db_column='CompanyID')  # Field name made lowercase.
    year = models.SmallIntegerField(db_column='Year')  # Field name made lowercase.
    no = models.IntegerField(db_column='No')  # Field name made lowercase.
    companyname = models.CharField(max_length=12, blank=True, null=True)
    address1 = models.CharField(db_column='Address1', max_length=50, blank=True, null=True)  # Field name made lowercase.
    address2 = models.CharField(db_column='Address2', max_length=50, blank=True, null=True)  # Field name made lowercase.
    address3 = models.CharField(db_column='Address3', max_length=50, blank=True, null=True)  # Field name made lowercase.
    gst = models.CharField(max_length=36, blank=True, null=True)
    phone1 = models.CharField(db_column='Phone1', max_length=50, blank=True, null=True)  # Field name made lowercase.
    hed = models.CharField(max_length=24)
    pono = models.IntegerField()
    date = models.DateTimeField(db_column='Date')  # Field name made lowercase.
    ag = models.CharField(db_column='Ag', max_length=21)  # Field name made lowercase.
    orderno = models.CharField(db_column='OrderNo', max_length=50, blank=True, null=True)  # Field name made lowercase.
    styleno = models.CharField(db_column='StyleNo', max_length=35, blank=True, null=True)  # Field name made lowercase.
    duedate = models.DateTimeField(db_column='DueDate', blank=True, null=True)  # Field name made lowercase.
    name = models.CharField(db_column='Name', max_length=35, blank=True, null=True)  # Field name made lowercase.
    deliveryothers = models.CharField(db_column='DeliveryOthers', max_length=50, blank=True, null=True)  # Field name made lowercase.
    accname = models.CharField(max_length=35, blank=True, null=True)
    itemspec = models.CharField(db_column='Itemspec', max_length=50, blank=True, null=True)  # Field name made lowercase.
    szname = models.CharField(max_length=50, blank=True, null=True)
    sizespec = models.CharField(db_column='SizeSpec', max_length=255, blank=True, null=True)  # Field name made lowercase.
    clrname = models.CharField(max_length=50, blank=True, null=True)
    quantity = models.DecimalField(db_column='Quantity', max_digits=18, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    altquantity = models.DecimalField(db_column='AltQuantity', max_digits=18, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    rate = models.DecimalField(db_column='Rate', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    per = models.CharField(db_column='Per', max_length=50, blank=True, null=True)  # Field name made lowercase.
    hsncode = models.CharField(max_length=20, blank=True, null=True)
    tax = models.CharField(max_length=50, blank=True, null=True)
    amount = models.DecimalField(db_column='Amount', max_digits=19, decimal_places=4, blank=True, null=True)  # Field name made lowercase.
    suuplierid = models.IntegerField(blank=True, null=True)
    supplier = models.CharField(max_length=35, blank=True, null=True)
    sadd1 = models.CharField(max_length=50, blank=True, null=True)
    sadd2 = models.CharField(max_length=50, blank=True, null=True)
    sadd3 = models.CharField(max_length=50, blank=True, null=True)
    scity = models.CharField(max_length=51, blank=True, null=True)
    gstno = models.CharField(db_column='GSTNo', max_length=50, blank=True, null=True)  # Field name made lowercase.
    state = models.CharField(max_length=30, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'vue_acc_podetails'
