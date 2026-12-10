"""API-тесты дополнительных действий."""

from rest_framework import status
from rest_framework.test import APITestCase

from portfolio.models import Artwork, Technique


class ArtworkActionTests(APITestCase):
    """Проверка дополнительных действий каталога."""

    @classmethod
    def setUpTestData(cls):
        """Создаёт работы с разными статусами продажи."""
        technique = Technique.objects.create(name="Акварель")

        cls.artwork_for_sale = Artwork.objects.create(
            title="Морской пейзаж",
            technique=technique,
            year=2024,
            price="5000.00",
            for_sale=True,
        )

        cls.artwork_not_for_sale = Artwork.objects.create(
            title="Утренний пейзаж",
            technique=technique,
            year=2025,
            for_sale=False,
        )

    def test_for_sale_action(self):
        """Проверяет получение только работ на продажу."""
        response = self.client.get("/api/artworks/for-sale/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

        results = response.data["results"]

        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["id"], self.artwork_for_sale.pk)
        self.assertTrue(results[0]["for_sale"])

        self.assertEqual(Artwork.objects.count(), 2)

    def test_for_sale_action_empty(self):
        """Проверяет ответ при отсутствии работ на продажу."""
        self.artwork_for_sale.for_sale = False
        self.artwork_for_sale.save()

        response = self.client.get("/api/artworks/for-sale/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 0)
        self.assertEqual(response.data["results"], [])
