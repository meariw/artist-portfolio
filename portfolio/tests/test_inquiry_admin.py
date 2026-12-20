"""Тесты валидации запросов о покупке в админке."""

from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from portfolio.models import Artwork, Inquiry, Technique


class InquiryAdminTests(TestCase):
    """Проверка бизнес-правила в административной панели."""

    @classmethod
    def setUpTestData(cls):
        """Подготавливает пользователей, работы и запрос."""
        call_command("create_demo_users", stdout=StringIO())

        user_model = get_user_model()
        cls.manager = user_model.objects.get(username="manager")
        cls.anna = user_model.objects.get(username="anna")

        technique = Technique.objects.create(name="Акварель")

        cls.sale_artwork = Artwork.objects.create(
            title="Работа на продажу",
            technique=technique,
            year=2024,
            for_sale=True,
            price="5000.00",
        )

        cls.collection_artwork = Artwork.objects.create(
            title="Работа из коллекции",
            technique=technique,
            year=2024,
            for_sale=False,
        )

        cls.inquiry = Inquiry.objects.create(
            artwork=cls.sale_artwork,
            owner=cls.anna,
            message="Первоначальный запрос",
        )

    def setUp(self):
        """Открывает сессию сотрудника."""
        self.client.force_login(self.manager)

        self.add_url = reverse("admin:portfolio_inquiry_add")
        self.change_url = reverse(
            "admin:portfolio_inquiry_change",
            args=[self.inquiry.pk],
        )

    def post_inquiry(self, url, artwork, message):
        """Отправляет данные административной формы."""
        return self.client.post(
            url,
            {
                "artwork": artwork.pk,
                "owner": self.anna.pk,
                "message": message,
            },
        )

    def assert_rejected(self, response, before):
        """Проверяет ошибку формы и неизменность базы."""
        self.assertEqual(response.status_code, 200)
        self.assertFormError(
            response.context["adminform"].form,
            "artwork",
            "Эта работа не выставлена на продажу.",
        )
        self.assertEqual(list(Inquiry.objects.values()), before)

    def test_create_inquiry_for_sale(self):
        """Разрешает запрос на продаваемую работу."""
        self.assertTrue(self.manager.is_staff)
        self.assertFalse(self.manager.is_superuser)

        response = self.post_inquiry(
            self.add_url,
            self.sale_artwork,
            "Новый запрос",
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(Inquiry.objects.count(), 2)

        inquiry = Inquiry.objects.get(message="Новый запрос")
        self.assertEqual(inquiry.artwork, self.sale_artwork)
        self.assertEqual(inquiry.owner, self.anna)

    def test_create_inquiry_for_collection(self):
        """Запрещает создание запроса на работу из коллекции."""
        before = list(Inquiry.objects.values())

        response = self.post_inquiry(
            self.add_url,
            self.collection_artwork,
            "Новый запрос",
        )

        self.assert_rejected(response, before)

    def test_change_artwork_to_collection(self):
        """Запрещает замену работы на работу из коллекции."""
        before = list(Inquiry.objects.values())

        response = self.post_inquiry(
            self.change_url,
            self.collection_artwork,
            "Изменённый запрос",
        )

        self.assert_rejected(response, before)

    def test_change_artwork_to_for_sale(self):
        """Разрешает замену работы на продаваемую."""
        self.collection_artwork.for_sale = True
        self.collection_artwork.price = "6000.00"
        self.collection_artwork.save()

        response = self.post_inquiry(
            self.change_url,
            self.collection_artwork,
            "Изменённый запрос",
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(Inquiry.objects.count(), 1)

        self.inquiry.refresh_from_db()
        self.assertEqual(self.inquiry.artwork, self.collection_artwork)

    def test_edit_inquiry_after_sale_ends(self):
        """Сохраняет возможность редактирования старого запроса."""
        self.sale_artwork.for_sale = False
        self.sale_artwork.save(update_fields=["for_sale"])

        response = self.post_inquiry(
            self.change_url,
            self.sale_artwork,
            "Изменённое сообщение",
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(Inquiry.objects.count(), 1)

        self.inquiry.refresh_from_db()
        self.assertEqual(self.inquiry.artwork, self.sale_artwork)
        self.assertEqual(self.inquiry.owner, self.anna)
        self.assertEqual(self.inquiry.message, "Изменённое сообщение")
        self.assertFalse(self.inquiry.artwork.for_sale)
