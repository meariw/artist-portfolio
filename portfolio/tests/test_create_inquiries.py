"""Тесты дополнительного действия создания запросов о покупке."""

import json
from datetime import date

from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from portfolio.models import Artwork, Inquiry, Technique


class CreateInquiriesTests(APITestCase):
    """Проверка создания запросов через дополнительное действие."""

    @classmethod
    def setUpTestData(cls):
        """Создаёт тестовые данные."""
        cls.user = get_user_model().objects.create_user(
            username="anna",
        )

        technique = Technique.objects.create(name="Акварель")

        cls.available = Artwork.objects.create(
            title="Работа на продажу",
            technique=technique,
            year=date.today().year,
            price=5000,
            for_sale=True,
        )

        cls.collection = Artwork.objects.create(
            title="Работа из коллекции",
            technique=technique,
            year=date.today().year,
            for_sale=False,
        )

    def setUp(self):
        """Подготавливает данные запроса."""
        self.client.force_authenticate(user=self.user)
        self.payload = {
            "message": "Хочу приобрести работу."
        }

    def test_create_inquiry(self):
        """Создаёт запрос для продаваемой работы."""
        response = self.client.post(
            f"/api/artworks/{self.available.pk}/create-inquiries/",
            self.payload,
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(Inquiry.objects.count(), 1)

        inquiry = Inquiry.objects.get()

        self.assertEqual(inquiry.artwork, self.available)
        self.assertEqual(inquiry.owner, self.user)
        self.assertEqual(inquiry.message, self.payload["message"])

    def test_artwork_not_found(self):
        """Возвращает 404 для несуществующей работы."""
        response = self.client.post(
            "/api/artworks/99999/create-inquiries/",
            self.payload,
            format="json",
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(Inquiry.objects.count(), 0)

    def test_both_endpoints_require_authentication(self):
        """Проверяет необходимость входа для обоих адресов."""
        self.client.force_authenticate(user=None)

        regular = self.client.post(
            "/api/inquiries/",
            {
                "artwork": self.available.pk,
                **self.payload,
            },
            format="json",
        )

        action_response = self.client.post(
            f"/api/artworks/{self.available.pk}/create-inquiries/",
            self.payload,
            format="json",
        )

        self.assertEqual(regular.status_code, 403)
        self.assertEqual(action_response.status_code, 403)
        self.assertEqual(Inquiry.objects.count(), 0)

    def test_both_endpoints_use_same_validation(self):
        """Проверяет общую валидацию для обоих адресов."""
        regular = self.client.post(
            "/api/inquiries/",
            {
                "artwork": self.collection.pk,
                **self.payload,
            },
            format="json",
        )

        action_response = self.client.post(
            f"/api/artworks/{self.collection.pk}/create-inquiries/",
            self.payload,
            format="json",
        )

        self.assertEqual(regular.status_code, 400)
        self.assertEqual(action_response.status_code, 400)
        self.assertIn("artwork", regular.data)
        self.assertEqual(regular.data, action_response.data)
        self.assertEqual(Inquiry.objects.count(), 0)
    def test_non_object_json(self):
        """Отклоняет JSON, не являющийся объектом."""
        for payload in ([], "строка", 123, True, None):
            with self.subTest(payload=payload):
                regular = self.client.post(
                    "/api/inquiries/",
                    json.dumps(payload),
                    content_type="application/json",
                )

                action_response = self.client.post(
                    f"/api/artworks/{self.available.pk}/create-inquiries/",
                    json.dumps(payload),
                    content_type="application/json",
                )

                self.assertEqual(regular.status_code, 400)
                self.assertEqual(action_response.status_code, 400)
                self.assertEqual(regular.data, action_response.data)
                self.assertEqual(Inquiry.objects.count(), 0)

    def test_malformed_json(self):
        """Отклоняет синтаксически некорректный JSON."""
        payload = '{"message":'

        regular = self.client.post(
            "/api/inquiries/",
            payload,
            content_type="application/json",
        )

        action_response = self.client.post(
            f"/api/artworks/{self.available.pk}/create-inquiries/",
            payload,
            content_type="application/json",
        )

        self.assertEqual(regular.status_code, 400)
        self.assertEqual(action_response.status_code, 400)
        self.assertEqual(regular.data, action_response.data)
        self.assertEqual(Inquiry.objects.count(), 0)

    def test_invalid_message(self):
        """Проверяет одинаковую валидацию сообщения."""
        for payload in ({}, {"message": ""}, {"message": None}):
            with self.subTest(payload=payload):
                regular = self.client.post(
                    "/api/inquiries/",
                    {"artwork": self.available.pk, **payload},
                    format="json",
                )

                action_response = self.client.post(
                    f"/api/artworks/{self.available.pk}/create-inquiries/",
                    payload,
                    format="json",
                )

                self.assertEqual(regular.status_code, 400)
                self.assertEqual(action_response.status_code, 400)
                self.assertIn("message", regular.data)
                self.assertEqual(regular.data, action_response.data)
                self.assertEqual(Inquiry.objects.count(), 0)

    def test_url_artwork_priority(self):
        """Проверяет приоритет идентификатора работы из адреса."""
        response = self.client.post(
            f"/api/artworks/{self.available.pk}/create-inquiries/",
            {"artwork": self.collection.pk, **self.payload},
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(Inquiry.objects.count(), 1)

        inquiry = Inquiry.objects.get()
        self.assertEqual(inquiry.artwork, self.available)
        self.assertEqual(inquiry.owner, self.user)

        before = list(Inquiry.objects.values())

        response = self.client.post(
            f"/api/artworks/{self.collection.pk}/create-inquiries/",
            {"artwork": self.available.pk, **self.payload},
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn("artwork", response.data)
        self.assertEqual(list(Inquiry.objects.values()), before)
