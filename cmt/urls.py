from django.urls import path
from . import views

urlpatterns = [
    path('rework/', views.rework_api, name='rework_api'),
    path('rework/<int:pk>/', views.rework_api, name='rework_details'),
    path('rework-list/', views.rework_list, name='rework_list'),
    path('rejection/', views.rejection_api, name='rejection_api'),
    path('rejection/<int:pk>/', views.rejection_api, name='rejection_details'),
    path('rejection-list/', views.rejection_list, name='rejection_list'),
    path('cutting-details/', views.cutting_details, name='cutting_details'),
]
