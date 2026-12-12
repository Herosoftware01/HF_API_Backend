"""
URL configuration for backend project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path,include
from django.conf.urls.static import static
from django.conf import settings


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('herofashion.urls')),
    path('qcapp/', include('qcapp.urls')),
    path('syncfushion/', include('syncfushion.urls')),
    path('bit_checking/', include('bit_checking.urls')) ,
    path('advance/', include('advance.urls')),
    path('reports/', include('reports.urls')) ,
    path('imp_reports/', include('imp_reports.urls')),
    # path('chat/', include('chat.urls')),
    path('api/chat_app/', include('chat_app.urls')),
    path('chatbot/', include('chatbot.urls')),
    path('api/chat_app/', include('chat_app.urls')),
    path('n8n/', include('n8n.urls')),
    path('bundle_tracking/', include('bundle_tracking.urls')),
    path('production_live_scan/', include('production_live_scan.urls')),
    path('fashionr/', include('fashionr.urls')),
    path('dcapp/', include('dc_app.urls')),
    path('accessory/', include('bit_checking.urls')) ,
    path('software_cost/', include('software_cost.urls')) ,
    path('skill_app/', include('Salary_Confirmation.urls')) ,
    path('gateinward/', include('GateInward.urls')) ,
    path('finance/', include('finance.urls')) ,
    path('rollchecking/', include('RollChecking.urls')) ,
    path('greyrollchecking/', include('GreyRollChecking.urls')) ,
    path('hr_module/', include('hr_module.urls')) ,
    path('incentive_debit/', include('incentive_debit.urls')) ,
    path('weighing/', include('weighing.urls')),
    path('cutting_module/', include('cutting_module.urls')),
    path('grievance/', include('Grievance.urls')),
    path('cmt/', include('cmt.urls')),
    path('production_master/', include('production_master.urls')),
] 


if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.STAFF_IMAGES_URL, document_root=settings.STAFF_IMAGES_ROOT)
    urlpatterns += static(settings.ORDER_IMAGES_URL, document_root=settings.ORDER_IMAGES_ROOT)
    urlpatterns += static(settings.WORKENTRY_IMAGES_URL, document_root=settings.WORKENTRY_IMAGES_ROOT)
    urlpatterns += static(settings.DC_RECEIVER_IMAGES_URL, document_root=settings.DC_RECEIVER_IMAGES_ROOT)
    urlpatterns += static(settings.ROLL_CHECKING_IMAGES_URL, document_root=settings.ROLL_CHECKING_IMAGES_ROOT)
    urlpatterns += static(settings.CORAROLL_CHECKING_IMAGES_URL, document_root=settings.CORAROLL_CHECKING_IMAGES_ROOT)
    urlpatterns += static(settings.DEFECT_IMAGES_URL, document_root=settings.DEFECT_IMAGES_ROOT)

