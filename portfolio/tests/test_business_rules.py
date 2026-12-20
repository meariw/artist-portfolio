"""Тесты дополнительных бизнес-правил каталога."""

from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from rest_framework.test import APITestCase

from portfolio.models import Artwork, Technique


class BusinessRulesTests(APITestCase):
    """Проверка года, цены и прав управления каталогом."""

    @classmethod
    def setUpTestData(cls):
        """Создаёт данные для тестирования."""
        user_model = get_user_model()

        cls.manager = user_model.objects.create_user(
            username="manager",
            is_staff=True,
        )

        cls.user = user_model.objects.create_user(
            username="anna",
        )

        cls.staff = user_model.objects.create_user(
            username="staff",
            is_staff=True,
        )

        permissions = Permission.objects.filter(
            content_type__app_label="portfolio",
            content_type__model="artwork",
        )
        cls.manager.user_permissions.set(permissions)

        cls.technique = Technique.objects.create(
            name="Акварель",
        )

        cls.artwork = Artwork.objects.create(
            title="Личная коллекция",
            technique=cls.technique,
            year=date.today().year,
            for_sale=False,
        )

    def setUp(self):
        """Подготавливает корректный запрос сотрудника."""
        self.client.force_authenticate(user=self.manager)
        self.payload = {
            "title": "Новая работа",
            "technique": self.technique.pk,
            "year": date.today().year,
            "for_sale": True,
            "price": "5000.00",
            "framed": False,
        }

    def assert_invalid_creation(self, field):
        """Проверяет отказ в создании и неизменность данных."""
        before = list(Artwork.objects.values())

        response = self.client.post(
            "/api/artworks/",
            self.payload,
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn(field, response.data)
        self.assertEqual(list(Artwork.objects.values()), before)

    def test_valid_artwork(self):
        """Разрешает создание работы с корректным годом и ценой."""
        response = self.client.post(
            "/api/artworks/",
            self.payload,
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(Artwork.objects.count(), 2)

        artwork = Artwork.objects.get(pk=response.data["id"])
        self.assertEqual(artwork.year, date.today().year)
        self.assertEqual(artwork.price, Decimal("5000.00"))
        self.assertTrue(artwork.for_sale)

    def test_minimum_sale_price(self):
        """Разрешает минимальную положительную цену."""
        self.payload["price"] = "0.01"

        response = self.client.post(
            "/api/artworks/",
            self.payload,
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(Artwork.objects.count(), 2)

        artwork = Artwork.objects.get(pk=response.data["id"])
        self.assertEqual(artwork.price, Decimal("0.01"))
        self.assertTrue(artwork.for_sale)

    def test_future_year(self):
        """Запрещает год создания в будущем."""
        self.payload["year"] = date.today().year + 1
        self.assert_invalid_creation("year")

    def test_invalid_sale_prices(self):
        """Запрещает нулевую, отрицательную и отсутствующую цену."""
        for price in ("0.00", "-100.00", None):
            with self.subTest(price=price):
                self.payload["price"] = price
                self.assert_invalid_creation("price")

    def test_missing_sale_price(self):
        """Запрещает создание продаваемой работы без поля цены."""
        del self.payload["price"]

        self.assert_invalid_creation("price")

    def test_collection_without_price(self):
        """Разрешает работу из коллекции без цены."""
        self.payload["for_sale"] = False
        self.payload["price"] = None

        response = self.client.post(
            "/api/artworks/",
            self.payload,
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        artwork = Artwork.objects.get(pk=response.data["id"])
        self.assertIsNone(artwork.price)
        self.assertFalse(artwork.for_sale)

    def test_patch_sale_without_price(self):
        """Запрещает выставлять работу на продажу без цены."""
        response = self.client.patch(
            f"/api/artworks/{self.artwork.pk}/",
            {"for_sale": True},
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("price", response.data)

        self.artwork.refresh_from_db()
        self.assertFalse(self.artwork.for_sale)
        self.assertIsNone(self.artwork.price)

    def test_patch_remove_sale_price(self):
        """Запрещает обнуление цены продаваемой работы."""
        url = f"/api/artworks/{self.artwork.pk}/"

        response = self.client.patch(
            url,
            {"for_sale": True, "price": "5000.00"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)

        before = list(Artwork.objects.values())

        for price in (None, "0.00", "-1.00"):
            with self.subTest(price=price):
                response = self.client.patch(
                    url,
                    {"price": price},
                    format="json",
                )

                self.assertEqual(response.status_code, 400)
                self.assertIn("price", response.data)
                self.assertEqual(
                    list(Artwork.objects.values()),
                    before,
                )

    def test_guest_cannot_create(self):
        """Запрещает гостю создавать работы."""
        self.client.force_authenticate(user=None)

        response = self.client.post(
            "/api/artworks/",
            self.payload,
            format="json",
        )

        self.assertEqual(response.status_code, 403)
        self.assertEqual(Artwork.objects.count(), 1)

    def test_user_cannot_create(self):
        """Запрещает обычному пользователю создавать работы."""
        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            "/api/artworks/",
            self.payload,
            format="json",
        )

        self.assertEqual(response.status_code, 403)
        self.assertEqual(Artwork.objects.count(), 1)

    def test_users_without_permissions_cannot_write(self):
        """Запрещает запись пользователям без разрешений."""
        before = list(Artwork.objects.values())

        for user in (None, self.user, self.staff):
            self.client.force_authenticate(user=user)

            for method in ("post", "put", "patch", "delete"):
                with self.subTest(user=user, method=method):
                    url = (
                        "/api/artworks/"
                        if method == "post"
                        else f"/api/artworks/{self.artwork.pk}/"
                    )

                    response = getattr(self.client, method)(
                        url,
                        self.payload,
                        format="json",
                    )

                    self.assertEqual(response.status_code, 403)
                    self.assertEqual(
                        list(Artwork.objects.values()),
                        before,
                    )

    def test_model_validation(self):
        """Проверяет валидацию цены на уровне модели."""
        self.artwork.for_sale = True

        with self.assertRaises(ValidationError) as error:
            self.artwork.full_clean()

        self.assertIn("price", error.exception.message_dict)

    def test_database_constraint(self):
        """Проверяет ограничение цены на уровне базы данных."""
        for price in (None, Decimal("0"), Decimal("-100")):
            with self.subTest(price=price):
                with self.assertRaises(IntegrityError):
                    with transaction.atomic():
                        Artwork.objects.create(
                            title="Некорректная работа",
                            technique=self.technique,
                            year=date.today().year,
                            for_sale=True,
                            price=price,
                        )

                self.assertEqual(Artwork.objects.count(), 1)
