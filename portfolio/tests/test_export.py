"""Тесты экспорта художественных работ в Excel."""

from datetime import timedelta
from decimal import Decimal
from io import BytesIO
from unittest.mock import patch

from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.test import RequestFactory, TestCase
from django.urls import reverse
from django.utils import timezone
from openpyxl import load_workbook

from portfolio.admin import ArtworkAdmin, InquiryAdmin
from portfolio.models import Artwork, Inquiry, Technique
from portfolio.resources import (
    ArtworkResource,
    InquiryResource,
    PriceListResource,
    SafeXLSX,
)


def create_manager():
    """Создаёт менеджера с разрешениями приложения."""
    manager = get_user_model().objects.create_user(
        username="manager",
        is_staff=True,
    )

    permissions = Permission.objects.filter(
        content_type__app_label="portfolio",
        content_type__model__in=[
            "technique", "artwork", "inquiry"
        ],
    )

    manager.user_permissions.set(permissions)

    return manager


def export_rows(resource, queryset):
    """Возвращает строки сформированного файла XLSX."""
    dataset = resource.export(queryset=queryset)
    content = SafeXLSX().export_data(dataset)

    workbook = load_workbook(BytesIO(content))
    rows = list(workbook.active.values)
    workbook.close()

    return rows


class ArtworkExportTests(TestCase):
    """Проверка выгрузки каталога в Excel."""

    @classmethod
    def setUpTestData(cls):
        """Создаёт сотрудника и художественные работы."""
        cls.user = create_manager()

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

    def get_export_queryset(self):
        """Получает выборку административной панели."""
        request = RequestFactory().get(
            "/admin/portfolio/artwork/export/"
        )
        request.user = self.user

        artwork_admin = ArtworkAdmin(Artwork, admin.site)
        return artwork_admin.get_export_queryset(request)

    def test_artwork_export(self):
        """Проверяет строки и значения выгруженного каталога."""
        rows = export_rows(
            ArtworkResource(),
            self.get_export_queryset(),
        )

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
        self.assertIsInstance(rows[1][4], (int, float))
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
        rows = export_rows(
            ArtworkResource(),
            Artwork.objects.none(),
        )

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

    def test_price_list_export(self):
        """Проверяет состав и значения прайс-листа."""
        rows = export_rows(
            PriceListResource(),
            self.get_export_queryset(),
        )

        self.assertEqual(
            rows[0],
            (
                "Название",
                "Техника",
                "Год создания",
                "Цена",
                "В раме",
            ),
        )

        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[1][0], self.first.title)
        self.assertEqual(rows[1][1], "Акварель")
        self.assertIsInstance(rows[1][2], int)
        self.assertEqual(rows[1][2], self.first.year)
        self.assertIsInstance(rows[1][3], (int, float))
        self.assertEqual(
            Decimal(str(rows[1][3])),
            self.first.price,
        )
        self.assertEqual(rows[1][4], "Да")

    def test_empty_price_list_export(self):
        """Проверяет прайс-лист при отсутствии продаваемых работ."""
        self.first.for_sale = False
        self.first.save()

        rows = export_rows(
            PriceListResource(),
            self.get_export_queryset(),
        )

        self.assertEqual(len(rows), 1)
        self.assertEqual(
            rows[0],
            (
                "Название",
                "Техника",
                "Год создания",
                "Цена",
                "В раме",
            ),
        )

    def test_manager_export_access(self):
        """Проверяет доступ менеджера к форме экспорта."""
        self.assertTrue(self.user.is_staff)
        self.assertFalse(self.user.is_superuser)

        self.client.force_login(self.user)

        response = self.client.get(
            reverse("admin:portfolio_artwork_export")
        )

        self.assertEqual(response.status_code, 200)

    def test_staff_without_permissions_cannot_export(self):
        """Запрещает экспорт сотруднику без разрешений."""
        staff = get_user_model().objects.create_user(
            username="staff",
            is_staff=True,
        )

        self.client.force_login(staff)

        response = self.client.get(
            reverse("admin:portfolio_artwork_export")
        )

        self.assertEqual(response.status_code, 403)


class InquiryExportTests(TestCase):
    """Проверка выгрузки запросов за последние 30 дней."""

    @classmethod
    def setUpTestData(cls):
        """Создаёт сотрудника, работу и запросы."""
        user_model = get_user_model()

        cls.user = create_manager()

        customer = user_model.objects.create_user(
            username="anna",
        )

        technique = Technique.objects.create(name="Масло")

        artwork = Artwork.objects.create(
            title="Натюрморт",
            technique=technique,
            year=2025,
            price=15000,
            for_sale=True,
        )

        cls.recent = Inquiry.objects.create(
            artwork=artwork,
            owner=customer,
            message="Хочу приобрести натюрморт.",
        )

        cls.old = Inquiry.objects.create(
            artwork=artwork,
            owner=customer,
            message="Старый запрос.",
        )

        Inquiry.objects.filter(pk=cls.old.pk).update(
            created_at=timezone.now() - timedelta(days=31)
        )

    def get_export_queryset(self):
        """Получает выборку запросов административной панели."""
        request = RequestFactory().get(
            "/admin/portfolio/inquiry/export/"
        )
        request.user = self.user

        inquiry_admin = InquiryAdmin(Inquiry, admin.site)
        return inquiry_admin.get_export_queryset(request)

    def test_recent_inquiries_export(self):
        """Проверяет состав и значения выгруженных запросов."""
        rows = export_rows(
            InquiryResource(),
            self.get_export_queryset(),
        )

        self.assertEqual(
            rows[0],
            (
                "Номер запроса",
                "Пользователь",
                "Работа",
                "Сообщение",
                "Дата создания",
            ),
        )

        self.assertEqual(len(rows), 2)
        self.assertEqual(int(rows[1][0]), self.recent.pk)
        self.assertEqual(rows[1][1], "anna")
        self.assertEqual(rows[1][2], "Натюрморт")
        self.assertEqual(rows[1][3], self.recent.message)
        self.assertEqual(
            rows[1][4],
            timezone.localtime(
                self.recent.created_at
            ).strftime("%d.%m.%Y"),
        )

    def test_empty_recent_inquiries_export(self):
        """Проверяет выгрузку при отсутствии недавних запросов."""
        Inquiry.objects.all().update(
            created_at=timezone.now() - timedelta(days=31)
        )

        rows = export_rows(
            InquiryResource(),
            self.get_export_queryset(),
        )

        self.assertEqual(len(rows), 1)
        self.assertEqual(
            rows[0],
            (
                "Номер запроса",
                "Пользователь",
                "Работа",
                "Сообщение",
                "Дата создания",
            ),
        )

    def test_export_date_boundaries(self):
        """Проверяет включение обеих границ периода."""
        now = timezone.now()
        date_from = now - timedelta(days=30)

        cases = (
            (date_from - timedelta(seconds=1), False),
            (date_from, True),
            (date_from + timedelta(seconds=1), True),
            (now - timedelta(seconds=1), True),
            (now, True),
            (now + timedelta(seconds=1), False),
        )

        with patch("portfolio.admin.timezone.now", return_value=now):
            for created_at, expected in cases:
                with self.subTest(created_at=created_at):
                    Inquiry.objects.filter(
                        pk=self.recent.pk
                    ).update(created_at=created_at)

                    rows = export_rows(
                        InquiryResource(),
                        self.get_export_queryset(),
                    )

                    exported_ids = [
                        int(row[0]) for row in rows[1:]
                    ]

                    self.assertEqual(
                        exported_ids,
                        [self.recent.pk] if expected else [],
                    )

    def test_manager_export_access(self):
        """Проверяет доступ менеджера к экспорту запросов."""
        self.assertTrue(self.user.is_staff)
        self.assertFalse(self.user.is_superuser)

        self.client.force_login(self.user)

        response = self.client.get(
            reverse("admin:portfolio_inquiry_export")
        )

        self.assertEqual(response.status_code, 200)

    def test_staff_without_permissions_cannot_export(self):
        """Запрещает экспорт запросов сотруднику без разрешений."""
        staff = get_user_model().objects.create_user(
            username="staff",
            is_staff=True,
        )

        self.client.force_login(staff)

        response = self.client.get(
            reverse("admin:portfolio_inquiry_export")
        )

        self.assertEqual(response.status_code, 403)
    def test_export_special_messages(self):
        """Проверяет экспорт нестандартных сообщений."""
        cases = (
            ("=1+1", "=1+1"),
            ("Первая\x0bВторая", "Первая\\u000BВторая"),
            (
                "А" * 32768,
                "А" * (32767 - len(" [текст сокращён]"))
                + " [текст сокращён]",
            ),
        )

        for original, expected in cases:
            with self.subTest(message=original[:30]):
                self.recent.message = original
                self.recent.save(update_fields=["message"])

                dataset = InquiryResource().export(
                    queryset=self.get_export_queryset(),
                )

                content = SafeXLSX().export_data(dataset)

                workbook = load_workbook(BytesIO(content))
                cell = workbook.active["D2"]

                self.assertEqual(cell.value, expected)
                self.assertEqual(cell.data_type, "s")

                workbook.close()

                self.recent.refresh_from_db()
                self.assertEqual(self.recent.message, original)
