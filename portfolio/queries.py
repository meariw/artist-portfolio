"""Сложные запросы к каталогу художественных работ."""

from datetime import date

from django.db.models import Q

from .models import Artwork


def new_or_framed_in_technique(technique_id):
    """Возвращает новые или оформленные работы выбранной техники."""
    return Artwork.objects.filter(
        (Q(year=date.today().year) | Q(framed=True))
        & Q(technique_id=technique_id)
        & ~Q(for_sale=False)
    )


def affordable_or_new_for_sale(max_price):
    """Возвращает недорогие или новые работы на продажу без рамы."""
    return Artwork.objects.filter(
        Q(for_sale=True)
        & (Q(price__lte=max_price) | Q(year=date.today().year))
        & ~Q(framed=True)
    )
