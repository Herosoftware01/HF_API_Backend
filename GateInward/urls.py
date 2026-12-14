from django.urls import path
from . import views 

urlpatterns = [
    path('po_details/', views.po_details, name='po_details'),
    path('po_inward/', views.GatemoduleInward, name='GatemoduleInward'),
    path('lot/',views.lotsticker , name='lotsticker'),
    path('accessories_inward/', views.accessories_inward_list_create, name='accessories_inward'),
    path('accessories_inward_detail/', views.accessories_inward_detail, name='accessories_inward_detail'),
]