"""Регистрация моделей в административной панели."""

from django.contrib import admin
from import_export.admin import ExportMixin
from import_export.formats.base_formats import XLSX
from simple_history.admin import SimpleHistoryAdmin

from .models import Artwork, Inquiry, Technique
from .resources import ArtworkResource


@admin.register(Artwork)
class ArtworkAdmin(ExportMixin, SimpleHistoryAdmin):
    """Администрирование и экспорт художественных работ."""

    resource_classes = [ArtworkResource]
    formats = [XLSX]

    def get_export_queryset(self, request):
        """Возвращает работы для экспорта вместе с техниками."""
        return super().get_export_queryset(
            request
        ).select_related("technique")


admin.site.register(Technique)
admin.site.register(Inquiry)
