"""Фильтры каталога художественных работ."""

import re

from django.core.exceptions import ValidationError
from django.forms.fields import IntegerField
from django_filters import rest_framework as filters

from .models import Artwork


class StrictIntegerField(IntegerField):
    """Поле для проверки целочисленных параметров."""

    def to_python(self, value):
        """Отклоняет значения, записанные не целым числом."""
        if value in self.empty_values:
            return None

        try:
            if not re.fullmatch(r"[+-]?[0-9]+", str(value)):
                raise ValueError

            return int(value)
        except ValueError as error:
            raise ValidationError(
                "Введите целое число.",
                code="invalid",
            ) from error


class IntegerFilter(filters.Filter):
    """Фильтр по целому числу."""

    field_class = StrictIntegerField


BOOLEAN_CHOICES = (
    ("true", "Да"),
    ("false", "Нет"),
    ("1", "Да (1)"),
    ("0", "Нет (0)"),
)


class ArtworkFilter(filters.FilterSet):
    """Фильтрация художественных работ."""

    technique = IntegerFilter(field_name="technique_id")
    year = IntegerFilter(field_name="year")

    price_max = filters.NumberFilter(
        field_name="price",
        lookup_expr="lte",
    )

    framed = filters.TypedChoiceFilter(
        field_name="framed",
        choices=BOOLEAN_CHOICES,
        coerce=lambda value: value in ("true", "1"),
    )

    for_sale = filters.TypedChoiceFilter(
        field_name="for_sale",
        choices=BOOLEAN_CHOICES,
        coerce=lambda value: value in ("true", "1"),
    )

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
