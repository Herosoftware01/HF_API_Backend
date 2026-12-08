from django.contrib import admin
from django.utils.html import format_html
from .models import MistakeMaster

@admin.register(MistakeMaster)
class MistakeMasterAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'mist_code',
        'mist_type',
        'mist_eng',
        'mist_ta',
        'mist_hin',
        'mist_img',
        'mist_position',
    )

    fields = (
        'mist_code',
        'mist_type',
        'mist_eng',
        'mist_ta',
        'mist_hin',
        'mist_img',
        'image_preview',
        'mist_position',
    )

    readonly_fields = ('image_preview',)

    search_fields = (
        'mist_code',
        'mist_type',
        'mist_eng',
        'mist_ta',
        'mist_hin',
    )

    list_filter = ('mist_type',)

    ordering = ('mist_position',)

    def image_preview(self, obj):
        if obj and obj.mist_img:
            return format_html(
                '<img src="{}" width="120" height="120" style="object-fit:contain;" />',
                obj.mist_img.url,
            )

        return 'No Image'

    image_preview.short_description = 'Image Preview'
