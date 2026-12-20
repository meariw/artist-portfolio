"""Регистрация моделей в административной панели."""

from datetime import timedelta

from django.contrib import admin
from django.db.models import Count
from django.utils import timezone
from import_export.admin import ExportMixin
from import_export.formats.base_formats import XLSX
from simple_history.admin import SimpleHistoryAdmin

from .forms import InquiryAdminForm
from .models import Artwork, Inquiry, Technique
from .resources import (
    ArtworkResource,
    InquiryResource,
    PriceListResource,
)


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

    resource_classes = [
        ArtworkResource,
        PriceListResource,
    ]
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

    def has_export_permission(self, request):
        """Проверяет право на экспорт художественных работ."""
        return self.has_view_permission(request)

    def get_export_queryset(self, request):
        """Возвращает работы для экспорта вместе с техниками."""
        return super().get_export_queryset(
            request
        ).select_related("technique")


@admin.register(Inquiry)
class InquiryAdmin(ExportMixin, admin.ModelAdmin):
    """Администрирование и экспорт запросов о покупке."""

    form = InquiryAdminForm
    resource_classes = [InquiryResource]
    formats = [XLSX]

    list_display = (
        "id",
        "artwork",
        "owner",
        "created_at",
    )

    search_fields = (
        "artwork__title",
        "owner__username",
    )

    date_hierarchy = "created_at"

    def has_export_permission(self, request):
        """Проверяет право на экспорт запросов о покупке."""
        return self.has_view_permission(request)

    def get_export_queryset(self, request):
        """Возвращает запросы за последние 30 дней."""
        date_to = timezone.now()
        date_from = date_to - timedelta(days=30)

        return super().get_export_queryset(request).filter(
            created_at__gte=date_from,
            created_at__lte=date_to,
        ).select_related("artwork", "owner")


admin.site.register(Technique)
