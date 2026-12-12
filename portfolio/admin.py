"""Регистрация моделей в административной панели."""

from django.contrib import admin
from django.db.models import Count
from import_export.admin import ExportMixin
from import_export.formats.base_formats import XLSX
from simple_history.admin import SimpleHistoryAdmin

from .models import Artwork, Inquiry, Technique
from .resources import ArtworkResource


class InquiryInline(admin.TabularInline):
    """Просмотр запросов о покупке внутри карточки работы."""

    model = Inquiry
    fields = ("owner", "message", "created_at")
    readonly_fields = ("owner", "message", "created_at")
    extra = 0
    can_delete = False
    max_num = 0


@admin.register(Artwork)
class ArtworkAdmin(ExportMixin, SimpleHistoryAdmin):
    """Администрирование и экспорт художественных работ."""

    resource_classes = [ArtworkResource]
    formats = [XLSX]

    list_display = (
        "title",
        "technique",
        "year",
        "price",
        "framed",
        "for_sale",
        "inquiry_count",
    )

    search_fields = ("title",)

    list_filter = (
        "technique",
        "year",
        "framed",
        "for_sale",
    )

    fieldsets = (
        (
            "Основная информация",
            {
                "fields": ("title", "technique", "year"),
            },
        ),
        (
            "Продажа и оформление",
            {
                "fields": ("price", "for_sale", "framed"),
            },
        ),
    )

    inlines = [InquiryInline]

    def get_queryset(self, request):
        """Получает работы и количество связанных запросов."""
        return super().get_queryset(request).annotate(
            total_inquiries=Count("inquiries")
        )

    @admin.display(
        description="Запросов",
        ordering="total_inquiries",
    )
    def inquiry_count(self, artwork):
        """Возвращает количество запросов о покупке."""
        return artwork.total_inquiries

    def get_export_queryset(self, request):
        """Возвращает работы для экспорта вместе с техниками."""
        return super().get_export_queryset(
            request
        ).select_related("technique")


admin.site.register(Technique)
admin.site.register(Inquiry)
