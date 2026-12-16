from django.urls import path
from . import views

urlpatterns = [

    path('emp-allocate/', views.GreyRoll_Employee_Details, name='RollEmployeeDetails'),
    path('roll-list/', views.GreyRoll_Checking, name='RollChecking'),
    path('checking-details/', views.GreyRollChecking_Details, name='RollCheckingDetails'),
    path('checking-image-upload/', views.GreyRollChecking_ImageUpload, name='RollCheckingImageUpload'),
    path('checking-defect/', views.GreyRollChecking_Defect, name='RollCheckingDefect'),
    
]