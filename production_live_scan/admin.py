from django.contrib import admin

# Register your models here.
from .models import AssemblyPassword,LiveReportAuto,LiveReportAutoLog

admin.site.register(AssemblyPassword)
admin.site.register(LiveReportAuto)


@admin.register(LiveReportAutoLog)
class LiveReportAutoLogAdmin(admin.ModelAdmin):
    list_display = ('scheduled_for', 'unit_name', 'status', 'attempts', 'detail', 'updated_at')
    list_filter = ('status', 'unit_name')
