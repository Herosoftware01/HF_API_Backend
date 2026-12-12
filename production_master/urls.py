from django.urls import path
from . import views

urlpatterns = [
    path('topbottom/', views.topbottom_list),
    path('topbottom/<int:pk>/', views.topbottom_detail),
    path('cat/', views.cat_list),
    path('cat/<int:pk>/', views.cat_detail),

    path('style_topbottom/', views.style_topbottom_list, name='style_topbottom_list'),

    path('styles/', views.style_list, name='style_list'),

    path('styles/<int:pk>/', views.style_detail, name='style_detail'),
]