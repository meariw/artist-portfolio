"""Валидаторы художественных работ."""

from datetime import date

from django.core.exceptions import ValidationError


def validate_year_not_in_future(value):
    """Проверяет, что год создания не находится в будущем."""
    if value > date.today().year:
        raise ValidationError(
            "Год создания не может быть в будущем."
        )

def validate_artwork_for_sale(artwork):
    """Проверяет доступность работы для покупки."""
    if not artwork.for_sale:
        raise ValidationError(
            "Эта работа не выставлена на продажу.",
            code="invalid",
        )
