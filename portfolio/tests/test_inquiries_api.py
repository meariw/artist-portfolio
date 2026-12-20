"""API-тесты запросов о покупке."""

from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase

from portfolio.models import Artwork, Inquiry, Technique


class InquiryAPITests(APITestCase):
    """Проверка создания и просмотра личных запросов."""

    @classmethod
    def setUpTestData(cls):
        """Подготавливает пользователей и художественные работы."""
        user_model = get_user_model()

        cls.anna = user_model.objects.create_user(username="anna")
        cls.boris = user_model.objects.create_user(username="boris")

        technique = Technique.objects.create(name="Акварель")

        cls.artwork_for_sale = Artwork.objects.create(
            title="Морской пейзаж",
            technique=technique,
            for_sale=True,
            year=2024,
            price="5000.00",
            framed=True,
        )

        cls.artwork_not_for_sale = Artwork.objects.create(
            title="Утренний пейзаж",
            technique=technique,
            for_sale=False,
            year=2025,
            framed=False,
        )

    def test_create_inquiry(self):
        """Проверяет создание запроса с правильным владельцем."""
        self.client.force_authenticate(user=self.anna)

        response = self.client.post(
            "/api/inquiries/",
            {
                "artwork": self.artwork_for_sale.pk,
                "message": "Уточните условия покупки",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Inquiry.objects.count(), 1)

        inquiry = Inquiry.objects.get()
        self.assertEqual(inquiry.owner, self.anna)
        self.assertEqual(inquiry.artwork, self.artwork_for_sale)
        self.assertEqual(inquiry.message, "Уточните условия покупки")

    def test_create_inquiry_not_for_sale(self):
        """Проверяет запрет покупки работы из личной коллекции."""
        self.client.force_authenticate(user=self.anna)

        response = self.client.post(
            "/api/inquiries/",
            {
                "artwork": self.artwork_not_for_sale.pk,
                "message": "Уточните условия покупки",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("artwork", response.data)
        self.assertEqual(Inquiry.objects.count(), 0)

    def test_create_inquiry_without_authentication(self):
        """Проверяет запрет создания запроса без авторизации."""
        response = self.client.post(
            "/api/inquiries/",
            {
                "artwork": self.artwork_for_sale.pk,
                "message": "Уточните условия покупки",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(Inquiry.objects.count(), 0)

    def test_list_only_own_inquiries(self):
        """Проверяет изоляцию личных запросов пользователей."""
        anna_inquiry = Inquiry.objects.create(
            artwork=self.artwork_for_sale,
            owner=self.anna,
            message="Запрос Анны",
        )

        Inquiry.objects.create(
            artwork=self.artwork_for_sale,
            owner=self.boris,
            message="Запрос Бориса",
        )

        self.client.force_authenticate(user=self.anna)

        response = self.client.get("/api/inquiries/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], anna_inquiry.pk)
        self.assertEqual(Inquiry.objects.count(), 2)

    def test_inquiries_for_same_technique(self):
        """Проверяет запросы на две работы одной техники."""
        response = self.client.get(
            "/api/artworks/",
            {"technique": self.artwork_for_sale.technique_id},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        artwork_ids = [
            item["id"] for item in response.data["results"]
        ]

        self.assertCountEqual(
            artwork_ids,
            [
                self.artwork_for_sale.pk,
                self.artwork_not_for_sale.pk,
            ],
        )
        self.assertEqual(
            self.artwork_for_sale.technique_id,
            self.artwork_not_for_sale.technique_id,
        )

        self.client.force_authenticate(user=self.anna)

        payload = {
            "artwork": self.artwork_for_sale.pk,
            "message": "Уточните условия покупки",
        }

        successful_response = self.client.post(
            "/api/inquiries/", payload, format="json"
        )

        self.assertEqual(
            successful_response.status_code,
            status.HTTP_201_CREATED,
        )

        payload["artwork"] = self.artwork_not_for_sale.pk

        failed_response = self.client.post(
            "/api/inquiries/", payload, format="json"
        )

        self.assertEqual(
            failed_response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )
        self.assertIn("artwork", failed_response.data)
        self.assertEqual(Inquiry.objects.count(), 1)

        inquiry = Inquiry.objects.get()
        self.assertEqual(inquiry.artwork, self.artwork_for_sale)
        self.assertEqual(inquiry.owner, self.anna)
        self.assertEqual(inquiry.message, "Уточните условия покупки")

    def test_collection_artwork_visible_but_not_for_sale(self):
        """Проверяет видимость работы и запрет запроса о покупке."""
        response = self.client.get(
            f"/api/artworks/{self.artwork_not_for_sale.pk}/"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data["id"], self.artwork_not_for_sale.pk
        )
        self.assertFalse(response.data["for_sale"])

        self.client.force_authenticate(user=self.anna)

        response = self.client.post(
            "/api/inquiries/",
            {
                "artwork": self.artwork_not_for_sale.pk,
                "message": "Уточните условия покупки",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("artwork", response.data)
        self.assertEqual(Inquiry.objects.count(), 0)

    def test_list_without_authentication(self):
        """Проверяет запрет просмотра запросов без входа."""
        response = self.client.get("/api/inquiries/")

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_delete_without_authentication(self):
        """Проверяет запрет удаления запроса без входа."""
        inquiry = Inquiry.objects.create(
            artwork=self.artwork_for_sale,
            owner=self.anna,
            message="Запрос Анны",
        )

        response = self.client.delete(
            f"/api/inquiries/{inquiry.pk}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.assertTrue(
            Inquiry.objects.filter(pk=inquiry.pk).exists()
        )

    def test_delete_own_inquiry(self):
        """Проверяет удаление своего запроса без удаления чужого."""
        inquiry = Inquiry.objects.create(
            artwork=self.artwork_for_sale,
            owner=self.anna,
            message="Запрос Анны",
        )

        other = Inquiry.objects.create(
            artwork=self.artwork_for_sale,
            owner=self.boris,
            message="Запрос Бориса",
        )

        self.client.force_authenticate(user=self.anna)

        response = self.client.delete(
            f"/api/inquiries/{inquiry.pk}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT,
        )

        self.assertFalse(
            Inquiry.objects.filter(pk=inquiry.pk).exists()
        )

        other.refresh_from_db()

        self.assertEqual(Inquiry.objects.count(), 1)
        self.assertEqual(other.owner, self.boris)
        self.assertEqual(other.artwork, self.artwork_for_sale)
        self.assertEqual(other.message, "Запрос Бориса")

    def test_delete_another_users_inquiry(self):
        """Проверяет запрет удаления чужого запроса."""
        inquiry = Inquiry.objects.create(
            artwork=self.artwork_for_sale,
            owner=self.boris,
            message="Запрос Бориса",
        )

        self.client.force_authenticate(user=self.anna)

        response = self.client.delete(
            f"/api/inquiries/{inquiry.pk}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND,
        )

        inquiry.refresh_from_db()

        self.assertEqual(Inquiry.objects.count(), 1)
        self.assertEqual(inquiry.owner, self.boris)
        self.assertEqual(inquiry.message, "Запрос Бориса")
        self.assertEqual(inquiry.artwork, self.artwork_for_sale)

    def test_cannot_override_inquiry_owner(self):
        """Проверяет невозможность подмены владельца запроса."""
        self.client.force_authenticate(user=self.anna)

        response = self.client.post(
            "/api/inquiries/",
            {
                "artwork": self.artwork_for_sale.pk,
                "message": "Запрос о покупке",
                "owner": self.boris.pk,
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
        )
        self.assertEqual(Inquiry.objects.count(), 1)

        inquiry = Inquiry.objects.get()
        self.assertEqual(inquiry.owner, self.anna)
