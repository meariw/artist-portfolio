"""API-тесты каталога художественных работ."""

from rest_framework import status
from rest_framework.test import APITestCase

from portfolio.models import Artwork, Technique
from .helpers import assert_artwork_results


class ArtworkAPITests(APITestCase):
    """Проверка работы каталога."""

    @classmethod
    def setUpTestData(cls):
        """Создаёт технику и 11 художественных работ."""
        technique = Technique.objects.create(name="Акварель")

        for number in range(9, 0, -1):
            Artwork.objects.create(
                title=f"Работа {number}",
                technique=technique,
                year=2025,
            )

        for _ in range(2):
            Artwork.objects.create(
                title="Этюд",
                technique=technique,
                year=2025,
            )

    def test_artwork_detail(self):
        """Проверяет доступ гостя к карточке и неизвестный id."""
        artwork = Artwork.objects.first()

        response = self.client.get(
            f"/api/artworks/{artwork.pk}/"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["id"], artwork.pk)

        response = self.client.get("/api/artworks/99999/")

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND,
        )

    def test_artwork_pagination(self):
        """Проверяет размер страниц и постоянный порядок работ."""
        first_page = self.client.get("/api/artworks/?page=1")
        second_page = self.client.get("/api/artworks/?page=2")

        self.assertEqual(first_page.status_code, status.HTTP_200_OK)
        self.assertEqual(second_page.status_code, status.HTTP_200_OK)

        self.assertEqual(first_page.data["count"], 11)
        self.assertEqual(second_page.data["count"], 11)

        first_results = first_page.data["results"]
        second_results = second_page.data["results"]

        self.assertEqual(len(first_results), 10)
        self.assertEqual(len(second_results), 1)

        self.assertIsNotNone(first_page.data["next"])
        self.assertIsNone(first_page.data["previous"])

        self.assertIsNone(second_page.data["next"])
        self.assertIsNotNone(second_page.data["previous"])

        first_ids = [item["id"] for item in first_results]
        second_ids = [item["id"] for item in second_results]

        expected_ids = list(
            Artwork.objects.order_by("title", "id")
            .values_list("id", flat=True)
        )

        self.assertEqual(first_ids + second_ids, expected_ids)
        self.assertEqual(len(set(first_ids + second_ids)), 11)

        self.assertEqual(first_results[-1]["title"], "Этюд")
        self.assertEqual(second_results[0]["title"], "Этюд")

        self.assertNotEqual(
            first_results[-1]["id"],
            second_results[0]["id"],
        )


class ArtworkFilterTests(APITestCase):
    """Проверка фильтрации художественных работ."""

    @classmethod
    def setUpTestData(cls):
        """Создаёт работы с различными характеристиками."""
        watercolor = Technique.objects.create(name="Акварель")
        oil = Technique.objects.create(name="Масло")

        cls.first = Artwork.objects.create(
            title="Морской пейзаж",
            technique=watercolor,
            year=2025,
            price="5000.00",
            framed=True,
            for_sale=True,
        )

        cls.second = Artwork.objects.create(
            title="Утренний пейзаж",
            technique=watercolor,
            year=2024,
            framed=False,
            for_sale=False,
        )

        cls.third = Artwork.objects.create(
            title="Натюрморт",
            technique=oil,
            year=2025,
            price="60000.00",
            framed=False,
            for_sale=True,
        )

        cls.fourth = Artwork.objects.create(
            title="Зимний пейзаж",
            technique=oil,
            year=2024,
            framed=True,
            for_sale=False,
        )

    def assert_filter_result(self, params, expected_ids):
        """Проверяет статус ответа и идентификаторы работ."""
        response = self.client.get("/api/artworks/", params)
        assert_artwork_results(self, response, expected_ids)

    def test_filter_by_technique(self):
        """Проверяет фильтрацию по технике."""
        self.assert_filter_result(
            {"technique": self.first.technique_id},
            [self.first.pk, self.second.pk],
        )

    def test_filter_by_year(self):
        """Проверяет фильтрацию по году."""
        self.assert_filter_result(
            {"year": 2025},
            [self.first.pk, self.third.pk],
        )

    def test_filter_by_price(self):
        """Проверяет ограничение максимальной цены."""
        self.assert_filter_result(
            {"price_max": 5000},
            [self.first.pk],
        )

        self.assert_filter_result(
            {"price_max": "4999.99"},
            [],
        )

    def test_filter_by_framed(self):
        """Проверяет фильтрацию по наличию рамы."""
        self.assert_filter_result(
            {"framed": "true"},
            [self.first.pk, self.fourth.pk],
        )

    def test_filter_by_for_sale(self):
        """Проверяет фильтрацию по статусу продажи."""
        self.assert_filter_result(
            {"for_sale": "true"},
            [self.first.pk, self.third.pk],
        )

    def test_combined_filters(self):
        """Проверяет комбинацию двух фильтров."""
        self.assert_filter_result(
            {
                "technique": self.first.technique_id,
                "framed": "true",
            },
            [self.first.pk],
        )

    def test_empty_filter_result(self):
        """Проверяет отсутствие подходящих работ."""
        self.assert_filter_result(
            {"technique": 99999},
            [],
        )

    def test_invalid_integer_filters(self):
        """Отклоняет некорректные целочисленные параметры."""
        for field in ("technique", "year"):
            for value in ("abc", "2025.5", "2025.0"):
                with self.subTest(field=field, value=value):
                    response = self.client.get(
                        "/api/artworks/",
                        {field: value},
                    )

                    self.assertEqual(
                        response.status_code,
                        status.HTTP_400_BAD_REQUEST,
                    )
                    self.assertIn(field, response.data)

    def test_invalid_boolean_filters(self):
        """Отклоняет недопустимые логические параметры."""
        for field in ("framed", "for_sale"):
            for value in ("abc", "2", "yes"):
                with self.subTest(field=field, value=value):
                    response = self.client.get(
                        "/api/artworks/",
                        {field: value},
                    )

                    self.assertEqual(
                        response.status_code,
                        status.HTTP_400_BAD_REQUEST,
                    )
                    self.assertIn(field, response.data)

    def test_boolean_filter_values(self):
        """Проверяет допустимые значения логических фильтров."""
        for value in ("false", "0"):
            with self.subTest(value=value):
                self.assert_filter_result(
                    {"framed": value},
                    [self.second.pk, self.third.pk],
                )
                self.assert_filter_result(
                    {"for_sale": value},
                    [self.second.pk, self.fourth.pk],
                )

        self.assert_filter_result(
            {"framed": "1"},
            [self.first.pk, self.fourth.pk],
        )
        self.assert_filter_result(
            {"for_sale": "1"},
            [self.first.pk, self.third.pk],
        )


class ArtworkSearchTests(APITestCase):
    """Проверка поиска художественных работ по названию."""

    @classmethod
    def setUpTestData(cls):
        """Создаёт работы для проверки поиска."""
        technique = Technique.objects.create(name="Акварель")

        cls.first = Artwork.objects.create(
            title="Морской пейзаж",
            technique=technique,
            year=2024,
        )

        cls.second = Artwork.objects.create(
            title="Лесной пейзаж",
            technique=technique,
            year=2025,
        )

        Artwork.objects.create(
            title="Натюрморт",
            technique=technique,
            year=2025,
        )

    def test_search_by_title(self):
        """Проверяет поиск по части названия работы."""
        response = self.client.get(
            "/api/artworks/",
            {"search": "пейзаж"},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 2)

        actual_ids = [
            item["id"] for item in response.data["results"]
        ]

        self.assertCountEqual(
            actual_ids,
            [self.first.pk, self.second.pk],
        )

    def test_search_without_matches(self):
        """Проверяет поиск без подходящих результатов."""
        response = self.client.get(
            "/api/artworks/",
            {"search": "несуществующая работа"},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 0)
        self.assertEqual(response.data["results"], [])
