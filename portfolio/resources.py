"""Ресурсы для экспорта данных каталога."""

from import_export import fields, resources, widgets
from django.utils import timezone

from .models import Artwork, Inquiry


class ArtworkResource(resources.ModelResource):
    """Ресурс для выгрузки художественных работ."""

    technique = fields.Field(column_name="technique")
    framed = fields.Field(column_name="framed")

    price = fields.Field(
        attribute="price",
        column_name="price",
        widget=widgets.DecimalWidget(coerce_to_string=False),
    )

    class Meta:  # pylint: disable=too-few-public-methods
        """Настройки экспорта."""

        model = Artwork
        name = "Полный каталог"
        fields = (
            "id",
            "title",
            "technique",
            "year",
            "price",
            "framed",
            "for_sale",
        )
        export_order = fields

    def dehydrate_technique(self, artwork):
        """Возвращает название техники."""
        return artwork.technique.name

    def dehydrate_framed(self, artwork):
        """Возвращает наличие рамы в текстовом виде."""
        return "Да" if artwork.framed else "Нет"


class PriceListResource(ArtworkResource):
    """Ресурс для выгрузки прайс-листа."""

    title = fields.Field(
        attribute="title",
        column_name="Название",
    )
    technique = fields.Field(column_name="Техника")
    year = fields.Field(
        attribute="year",
        column_name="Год создания",
        widget=widgets.IntegerWidget(coerce_to_string=False),
    )
    price = fields.Field(
        attribute="price",
        column_name="Цена",
        widget=widgets.DecimalWidget(coerce_to_string=False),
    )
    framed = fields.Field(column_name="В раме")

    class Meta:  # pylint: disable=too-few-public-methods
        """Настройки прайс-листа."""

        model = Artwork
        name = "Прайс-лист"
        fields = (
            "title",
            "technique",
            "year",
            "price",
            "framed",
        )
        export_order = fields

    def filter_export(self, queryset, **kwargs):
        """Оставляет только работы, выставленные на продажу."""
        return queryset.filter(for_sale=True)


class InquiryResource(resources.ModelResource):
    """Ресурс для выгрузки запросов о покупке."""

    id = fields.Field(
        attribute="id",
        column_name="Номер запроса",
    )
    owner = fields.Field(column_name="Пользователь")
    artwork = fields.Field(column_name="Работа")
    message = fields.Field(
        attribute="message",
        column_name="Сообщение",
    )
    created_at = fields.Field(column_name="Дата создания")

    class Meta:  # pylint: disable=too-few-public-methods
        """Настройки экспорта запросов."""

        model = Inquiry
        name = "Запросы за последние 30 дней"
        fields = (
            "id",
            "owner",
            "artwork",
            "message",
            "created_at",
        )
        export_order = fields

    def dehydrate_owner(self, inquiry):
        """Возвращает имя пользователя."""
        return inquiry.owner.username

    def dehydrate_artwork(self, inquiry):
        """Возвращает название художественной работы."""
        return inquiry.artwork.title

    def dehydrate_created_at(self, inquiry):
        """Возвращает дату в удобном формате."""
        return timezone.localtime(
            inquiry.created_at
        ).strftime("%d.%m.%Y")
