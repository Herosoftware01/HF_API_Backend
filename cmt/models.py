
from django.db import models

class Rework(models.Model):
    id = models.AutoField(primary_key=True)
    jobno = models.CharField(max_length=30)
    product = models.CharField(max_length=30)
    colour = models.CharField(max_length=100)
    finalchecker = models.CharField(max_length=100)
    plansl = models.IntegerField()
    size = models.CharField(max_length=10)
    rationo = models.IntegerField()
    plyno = models.IntegerField()
    date= models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

class Rework_Defect(models.Model):
    checking = models.ForeignKey( Rework, on_delete=models.PROTECT, related_name="defects")
    codeno = models.CharField(max_length=50)
    classification = models.CharField(max_length=200)