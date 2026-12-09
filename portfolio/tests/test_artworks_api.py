"""API-тесты каталога художественных работ."""

from rest_framework import status
from rest_framework.test import APITestCase

from portfolio.models import Artwork, Technique


class ArtworkAPITests(APITestCase):
    """Проверка работы каталога."""

    @classmethod
    def setUpTestData(cls):
        """Создаёт технику и 11 художественных работ."""
        technique = Technique.objects.create(name="Акварель")

        for number in range(1, 10):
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
