"""Фильтры каталога художественных работ."""

from django_filters import rest_framework as filters

from .models import Artwork


class ArtworkFilter(filters.FilterSet):
    """Фильтрация художественных работ."""

    technique = filters.NumberFilter(field_name="technique_id")
    year = filters.NumberFilter(field_name="year")
    price_max = filters.NumberFilter(
        field_name="price",
        lookup_expr="lte",
    )
    framed = filters.BooleanFilter(field_name="framed")
    for_sale = filters.BooleanFilter(field_name="for_sale")

    class Meta:
        """Настройки фильтрации."""

        model = Artwork
        fields = [
            "technique",
            "year",
            "price_max",
            "framed",
            "for_sale",
        ]
