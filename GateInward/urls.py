from django.urls import path
from . import views 

urlpatterns = [
    path('po_details/', views.po_details, name='po_details'),
    path("acc_po_details/", views.acc_po_details, name="acc_po_details"),
    path('po_inward/', views.GatemoduleInward, name='GatemoduleInward'),
    path('lot/',views.lotsticker , name='lotsticker'),
    path("get_scale_weight/",views.get_scale_weight,name="get_scale_weight"),
    path("accessories_batch_master/", views.batch_master_details, name="batch_list_create"),
    path("accessories_batch_master/<int:sl>/", views.batch_master_details, name="batch_detail"),
    path('accessories_inward/', views.accessories_inward_list_create, name='accessories_inward'),
    path('accessories_inward/<int:sl>/', views.accessories_inward_list_create, name='accessories_inward_list_create'),
    path('accessories_inward_detail/',views.accessories_inward_detail, name='accessories_inward_detail'),
    path('accessories_inward_detail/<int:sl>/',views.accessories_inward_detail, name='accessories_inward_detail'),
    path("batches/", views.batch_list_create, name="batch-list-create"),
    path("batches/<int:sl>/", views.batch_detail_update_delete, name="batch-detail"),
    path("accessories_wastage/", views.accessories_wastage_api, name="accessories-wastage-list"),
    path("accessories_wastage/<int:sl>/", views.accessories_wastage_api, name="accessories-wastage-detail"),
]