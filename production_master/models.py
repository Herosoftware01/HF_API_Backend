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
