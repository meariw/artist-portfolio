"""Тесты сложных запросов с Q-объектами."""

from datetime import date

from django.test import TestCase

from portfolio.models import Artwork, Technique
from portfolio.queries import (
    affordable_or_new_for_sale,
    new_or_framed_in_technique,
)


class ArtworkQueriesTests(TestCase):
    """Проверка сложных условий выборки художественных работ."""

    @classmethod
    def setUpTestData(cls):
        """Создаёт данные для проверки запросов."""
        cls.technique = Technique.objects.create(name="Акварель")
        other_technique = Technique.objects.create(name="Масло")
        current_year = date.today().year

        cls.new = Artwork.objects.create(
            title="Новая работа",
            technique=cls.technique,
            year=current_year,
            price=60000,
            for_sale=True,
            framed=False,
        )

        cls.framed = Artwork.objects.create(
            title="Работа в раме",
            technique=cls.technique,
            year=current_year - 1,
            price=5000,
            for_sale=True,
            framed=True,
        )

        cls.cheap = Artwork.objects.create(
            title="Недорогая работа",
            technique=cls.technique,
            year=current_year - 1,
            price=3000,
            for_sale=True,
            framed=False,
        )

        cls.collection = Artwork.objects.create(
            title="Личная коллекция",
            technique=cls.technique,
            year=current_year,
            for_sale=False,
            framed=True,
        )

        Artwork.objects.create(
            title="Новая работа из коллекции без рамы",
            technique=cls.technique,
            year=current_year,
            for_sale=False,
            framed=False,
        )

        cls.other = Artwork.objects.create(
            title="Другая техника",
            technique=other_technique,
            year=current_year,
            price=10000,
            for_sale=True,
            framed=True,
        )

        cls.expensive = Artwork.objects.create(
            title="Дорогая работа",
            technique=cls.technique,
            year=current_year - 1,
            price=70000,
            for_sale=True,
            framed=False,
        )

    def test_new_or_framed_in_technique(self):
        """Проверяет выборку новых или оформленных работ."""
        result = new_or_framed_in_technique(self.technique.pk)

        self.assertCountEqual(
            result,
            [self.new, self.framed],
        )

    def test_affordable_or_new_for_sale(self):
        """Проверяет выборку недорогих или новых работ."""
        result = affordable_or_new_for_sale(5000)

        self.assertCountEqual(
            result,
            [self.new, self.cheap],
        )
