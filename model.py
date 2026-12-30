# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = False` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.db import models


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
