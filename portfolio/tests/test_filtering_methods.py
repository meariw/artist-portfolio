"""Тесты дополнительных способов фильтрации записей."""

from rest_framework import status
from rest_framework.test import APITestCase

from portfolio.models import Artwork, Technique


class FilteringMethodsTests(APITestCase):
    """Проверка фильтрации через адрес и параметры запроса."""

    @classmethod
    def setUpTestData(cls):
        """Создаёт техники и работы для проверки фильтрации."""
        cls.oil = Technique.objects.create(name="Масло")
        watercolor = Technique.objects.create(name="Акварель")
        cls.empty = Technique.objects.create(name="Графика")

        cls.old = Artwork.objects.create(
            title="Старая работа",
            technique=cls.oil,
            year=2023,
            price=10000,
            for_sale=True,
        )

        cls.new = Artwork.objects.create(
            title="Новая работа",
            technique=cls.oil,
            year=2025,
            price=15000,
            for_sale=True,
        )

        cls.collection = Artwork.objects.create(
            title="Работа из коллекции",
            technique=cls.oil,
            year=2025,
            for_sale=False,
        )

        cls.other = Artwork.objects.create(
            title="Работа другой техники",
            technique=watercolor,
            year=2026,
            price=20000,
            for_sale=True,
        )

    def assert_result(self, response, expected_ids):
        """Проверяет статус ответа и состав полученной выборки."""
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], len(expected_ids))

        actual_ids = [
            item["id"] for item in response.data["results"]
        ]

        self.assertCountEqual(actual_ids, expected_ids)

    def test_filter_by_path(self):
        """Проверяет фильтрацию по аргументу пути."""
        response = self.client.get(
            f"/api/techniques/{self.oil.pk}/artworks/"
        )

        self.assert_result(
            response,
            [self.old.pk, self.new.pk, self.collection.pk],
        )

    def test_unknown_technique(self):
        """Проверяет обращение к несуществующей технике."""
        response = self.client.get(
            "/api/techniques/99999/artworks/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND,
        )

    def test_empty_technique(self):
        """Проверяет технику без художественных работ."""
        response = self.client.get(
            f"/api/techniques/{self.empty.pk}/artworks/"
        )

        self.assert_result(response, [])

    def test_filter_by_query_parameter(self):
        """Проверяет отбор продаваемых работ по минимальному году."""
        response = self.client.get(
            "/api/artworks/for-sale/",
            {"year_min": 2025},
        )

        self.assert_result(
            response,
            [self.new.pk, self.other.pk],
        )

    def test_query_parameter_without_matches(self):
        """Проверяет отсутствие работ с подходящим годом."""
        response = self.client.get(
            "/api/artworks/for-sale/",
            {"year_min": 9999},
        )

        self.assert_result(response, [])

    def test_invalid_query_parameter(self):
        """Проверяет обработку некорректного значения года."""
        for value in ("abc", "2025.5", ""):
            with self.subTest(value=value):
                response = self.client.get(
                    "/api/artworks/for-sale/",
                    {"year_min": value},
                )

                self.assertEqual(
                    response.status_code,
                    status.HTTP_400_BAD_REQUEST,
                )
                self.assertIn("year_min", response.data)
