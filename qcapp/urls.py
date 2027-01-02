from django.urls import path
from .views import *
from .import views
from django.conf.urls.static import static
from django.conf import settings

from .views import QcAdminMistakeAPIView, QcAdminMistakeDetailAPIView

urlpatterns = [
    path('qcadmin_mistakes/', QcAdminMistakeAPIView.as_view(), name='qcadmin_mistakes'),
    path('qcadmin_mistakes/<int:pk>/', QcAdminMistakeDetailAPIView.as_view(), name='qcadmin_mistake_detail'),
    path('lines/', LineAPIView.as_view()),
    path('lines/<int:pk>/', LineAPIView.as_view()),
    path('get_bundle_data/', views.get_bundle_data, name='get_bundle_data'),
    path('save_piece/', views.save_piece, name='save_piece'),
    path("save_final_piece/", views.save_final_piece),
    path("check_bundle_entry_status/", views.check_bundle_entry_status),
    path("get_last_bundle/", views.get_last_bundle),
    # path("import_machine_details_from_excel/", views.import_machine_details_from_excel),
    path('machine-status/', machine_status_api),
    path('api/needle_details/', needle_details_api),
    path('machine_allocation_api/', views.machine_allocation_api, name='machine_allocation_api'),
    path('needle_report_api/', views.needle_report_api, name='needle_report_api'),\
    path('machine_attendance_api/', views.machine_attendance_api, name='machine_attendance_api'),
    path('qc_hourly_signature/', views.qc_hourly_signature, name='qc_hourly_signature'),


    path('api/machines/', MachineListAPIView.as_view(), name='machines-list'),
    path('api/units/', UnitListAPIView.as_view(), name='units-list'),
    path('api/lines/', LineListAPIView.as_view(), name='lines-list'),
    path('api/allocations/', MachineAllocationAPIView.as_view(), name='allocations-list-create'),
    path('api/allocations/<int:pk>/', MachineAllocationDetailAPIView.as_view(), name='allocations-detail'),
    path('api/employees/', EmployeeAPIView.as_view(), name='employees'),
    path('api/employees_and_staff/', Employee_and_staffAPIView.as_view(), name='employees_and_staff'),
    path('api/employees_and_staff_login/', Employee_and_staff_login_APIView.as_view(), name='employees_and_staff_login'),
    path('api/emp_allocate/', EmpAllocateAPIView.as_view(), name='emp-allocate'),
    path('api/process-sequence/', views.get_process_sequence, name='process-sequence'),
    path('api/machine/<path:identity>/', views.get_machine_employee),
    path('api/machine-transfer/', MachineTransferListCreateAPIView.as_view(), name='machine-transfer-list-create'),
    path('api/machine-transfer/<int:pk>/', MachineTransferDetailAPIView.as_view(), name='machine-transfer-detail'),
    path('get_order_measurements',views.get_order_measurements,name='get_order_measurements'),
    path("save-measurement/", views.save_measurement),
    path("final-save-measurement/", views.final_save_measurement),
    path("check-ironing-status/", views.check_ironing_status),
    path("get-existing-measurements/", views.get_existing_measurements),
    path("get_cutting_measurements/", views.get_cutting_measurements),
    path("unit_get_cutting_measurements/", views.unit_get_cutting_measurements),
    path("qcroving/", views.qcroving, name='qcroving'),
    path("qc_roving_summary/", views.qc_roving_summary, name='qc_roving_summary~'),
    path("allocate-report/", views.get_allocate_report, name='qc_reports'),
    path("allocate-live/", views.get_allocate_live, name='get_allocate_live'),
    path("completed-bundles/", views.get_completed_bundles, name='get_completed_bundles'),
    path("role_qc/", views.role_qc, name='role_qc'),
    path("qc_hourly_approval_api/", views.qc_hourly_approval_api, name='qc_hourly_approval_api'),
    path("qcroving_qcwise/",views.qcroving_qcwise, name='qcroving_qcwise'),
    path('contracts/', views.contract_list_api, name='contract-list-api'),
    path('employees/', views.employee_list_create_api, name='employee-list-create-api'),
    path(
        "save_measurementss/",
        views.save_measurementss,
        name="save_measurementss"
    ),
    path(
        "delete_measurementss/",
        views.delete_measurementss,
        name="delete_measurementss"
    ),
    path(
        "finalize_measurementss/",
        views.finalize_measurementss,
        name="finalize_measurementss"
    ),
    path(
        "mmst/orders/",
        views.get_mmst_orders
    ),

    path(
        "mmst/topbottom/",
        views.get_mmst_topbottom
    ),

    path(
        "mmst/types/",
        views.get_mmst_types
    ),

    path(
        "mmst/measurements/",
        views.get_mmst_measurements
    ),
    path(
        "measuremententry_save/",
        views.measuremententry_save
    ),
    path(
        "measuremententry_load/",
        views.measuremententry_load
    ),
    path(
        "measuremententry_delete/",
        views.measuremententry_delete
    ),
    path(
        "MeasurementPendingView/",
        views.CuttingMeasurementPendingAPIView.as_view()
    ),
    path(
        "plan-data-copy/",
        views.plan_data_copy
    ),
    path(
        "measurement-details/",
        views.get_measurement_details
    ),
    path("defects/", views.defect_api, name="defect_api"),
    path(
        "defects/<int:defect_id>/categories/",
        views.category_api,
        name="category_api"
    ),


]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.STAFF_IMAGES_URL, document_root=settings.STAFF_IMAGES_ROOT)
