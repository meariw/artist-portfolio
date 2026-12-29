"""Ресурсы для экспорта данных каталога."""

import re
from io import BytesIO

from django.utils import timezone
from import_export import fields, resources, widgets
from import_export.formats.base_formats import XLSX
from openpyxl import Workbook

from .models import Artwork, Inquiry

class SafeXLSX(XLSX):
    """Формат Excel с безопасной обработкой текстовых значений."""

    @staticmethod
    def prepare_text(value):
        """Подготавливает текст с учётом ограничений Excel."""
        value = re.sub(
            r"[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]",
            lambda match: f"\\u{ord(match.group()):04X}",
            value,
        )

        if len(value) > 32767:
            suffix = " [текст сокращён]"
            value = value[:32767 - len(suffix)] + suffix

        return value

    def export_data(self, dataset, **kwargs):
        """Формирует XLSX с сохранением типов ячеек."""
        workbook = Workbook()
        worksheet = workbook.active

        if dataset.headers:
            worksheet.append(dataset.headers)

        for row in dataset:
            worksheet.append([
                self.prepare_text(value)
                if isinstance(value, str)
                else value
                for value in row
            ])

            for cell in worksheet[worksheet.max_row]:
                if isinstance(cell.value, str):
                    cell.data_type = "s"

                if worksheet.cell(1, cell.column).value == "Цена":
                    cell.number_format = '#,##0.00 "₽"'

        output = BytesIO()
        workbook.save(output)
        workbook.close()

        return output.getvalue()


class ArtworkResource(resources.ModelResource):
    """Ресурс для выгрузки художественных работ."""

    id = fields.Field(
        attribute="id",
        column_name="Номер работы",
    )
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
    for_sale = fields.Field(column_name="На продажу")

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
        return "Обрамлена" if artwork.framed else "Не обрамлена"

    def dehydrate_for_sale(self, artwork):
        """Возвращает статус продажи в текстовом виде."""
        return "Продаётся" if artwork.for_sale else "Не продаётся"


class PriceListResource(ArtworkResource):
    """Ресурс для выгрузки прайс-листа."""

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
