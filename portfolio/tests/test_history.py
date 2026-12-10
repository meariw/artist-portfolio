"""Тесты истории изменений художественных работ."""

from decimal import Decimal

from django.test import TestCase

from portfolio.models import Artwork, Technique


class ArtworkHistoryTests(TestCase):
    """Проверка сохранения истории художественных работ."""

    @classmethod
    def setUpTestData(cls):
        """Создаёт художественную работу."""
        technique = Technique.objects.create(name="Акварель")

        cls.artwork = Artwork.objects.create(
            title="Морской пейзаж",
            technique=technique,
            year=2024,
            price=Decimal("5000.00"),
            for_sale=True,
            framed=True,
        )

    def test_artwork_creation_history(self):
        """Проверяет сохранение первоначального состояния."""
        self.assertEqual(self.artwork.history.count(), 1)

        record = self.artwork.history.first()

        self.assertEqual(record.price, Decimal("5000.00"))
        self.assertEqual(record.history_type, "+")

    def test_artwork_price_history(self):
        """Проверяет сохранение старой и новой цены."""
        self.artwork.price = Decimal("6000.00")
        self.artwork.save()

        self.assertEqual(self.artwork.history.count(), 2)

        latest_record = self.artwork.history.first()
        previous_record = latest_record.prev_record

        self.assertEqual(latest_record.price, Decimal("6000.00"))
        self.assertEqual(previous_record.price, Decimal("5000.00"))
        self.assertEqual(latest_record.history_type, "~")
