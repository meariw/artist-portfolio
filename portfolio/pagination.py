"""Настройки пагинации каталога."""

from rest_framework.pagination import PageNumberPagination


class ArtworkPagination(PageNumberPagination):
    """Разбиение каталога работ на страницы по 10 объектов."""

    page_size = 10
