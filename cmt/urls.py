from django.urls import path
from . import views

urlpatterns = [
    path('rework/', views.rework_api, name='rework_api'),
    path('rework/<int:pk>/', views.rework_api, name='rework_detail'),
    path('rework-list/', views.rework_list, name='rework_list'),
    path('cutting-details/', views.cutting_details, name='cutting_details'),
]
