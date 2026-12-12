"""Тесты экспорта художественных работ в Excel."""

from decimal import Decimal
from io import BytesIO

from django.contrib import admin
from django.contrib.auth import get_user_model
from django.test import RequestFactory, TestCase
from import_export.formats.base_formats import XLSX
from openpyxl import load_workbook

from portfolio.admin import ArtworkAdmin
from portfolio.models import Artwork, Technique
from portfolio.resources import ArtworkResource


class ArtworkExportTests(TestCase):
    """Проверка выгрузки каталога в Excel."""

    @classmethod
    def setUpTestData(cls):
        """Создаёт сотрудника и художественные работы."""
        cls.user = get_user_model().objects.create_superuser(
            username="manager",
            password="TestPassword123",
        )

        technique = Technique.objects.create(name="Акварель")

        cls.first = Artwork.objects.create(
            title="Морской пейзаж",
            technique=technique,
            year=2024,
            price=Decimal("5000.00"),
            framed=True,
            for_sale=True,
        )

        cls.second = Artwork.objects.create(
            title="Утренний пейзаж",
            technique=technique,
            year=2025,
            framed=False,
            for_sale=False,
        )

    def test_artwork_export(self):
        """Проверяет строки и значения выгруженного каталога."""
        request = RequestFactory().get(
            "/admin/portfolio/artwork/export/"
        )
        request.user = self.user

        artwork_admin = ArtworkAdmin(Artwork, admin.site)
        queryset = artwork_admin.get_export_queryset(request)

        dataset = ArtworkResource().export(queryset=queryset)
        content = XLSX().export_data(dataset)

        workbook = load_workbook(BytesIO(content))
        rows = list(workbook.active.values)
        workbook.close()

        self.assertEqual(
            rows[0],
            (
                "id",
                "title",
                "technique",
                "year",
                "price",
                "framed",
                "for_sale",
            ),
        )

        self.assertEqual(len(rows) - 1, 2)

        self.assertEqual(str(rows[1][0]), str(self.first.pk))
        self.assertEqual(rows[1][1], self.first.title)
        self.assertEqual(rows[1][2], "Акварель")
        self.assertEqual(int(rows[1][3]), self.first.year)
        self.assertEqual(
            Decimal(str(rows[1][4])),
            self.first.price,
        )
        self.assertEqual(rows[1][5], "Да")

        self.assertEqual(str(rows[2][0]), str(self.second.pk))
        self.assertEqual(rows[2][1], self.second.title)
        self.assertEqual(rows[2][2], "Акварель")
        self.assertEqual(rows[2][5], "Нет")

    def test_empty_artwork_export(self):
        """Проверяет выгрузку без записей."""
        dataset = ArtworkResource().export(
            queryset=Artwork.objects.none()
        )
        content = XLSX().export_data(dataset)

        workbook = load_workbook(BytesIO(content))
        rows = list(workbook.active.values)
        workbook.close()

        self.assertEqual(len(rows), 1)
        self.assertEqual(
            rows[0],
            (
                "id",
                "title",
                "technique",
                "year",
                "price",
                "framed",
                "for_sale",
            ),
        )
