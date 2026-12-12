"""Ресурсы для экспорта данных каталога."""

from import_export import fields, resources, widgets

from .models import Artwork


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
