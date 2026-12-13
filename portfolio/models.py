"""Модели предметной области портфолио художника."""

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from simple_history.models import HistoricalRecords

from .validators import validate_year_not_in_future


class Technique(models.Model):
    """Техника выполнения художественной работы."""

    name = models.CharField("Название", max_length=100, unique=True)

    class Meta:
        """Настройки модели техники."""

        verbose_name = "Техника"
        verbose_name_plural = "Техники"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Artwork(models.Model):
    """Художественная работа из портфолио."""

    title = models.CharField("Название", max_length=200)
    technique = models.ForeignKey(
        Technique,
        on_delete=models.PROTECT,
        related_name="artworks",
        verbose_name="Техника",
    )
    for_sale = models.BooleanField("Продаётся", default=False)
    year = models.PositiveSmallIntegerField(
        "Год создания",
        validators=[validate_year_not_in_future],
    )
    price = models.DecimalField(
        "Цена",
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
    )
    framed = models.BooleanField("Оформлена в раму", default=False)
    history = HistoricalRecords()

    class Meta:
        """Настройки модели художественной работы."""

        verbose_name = "Работа"
        verbose_name_plural = "Работы"
        ordering = ["title", "id"]
        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(for_sale=False)
                    | models.Q(price__isnull=False, price__gt=0)
                ),
                name="artwork_positive_sale_price",
            ),
        ]

    def clean(self):
        """Проверяет цену продаваемой работы."""
        super().clean()

        if self.for_sale and (
            self.price is None or self.price <= 0
        ):
            raise ValidationError({
                "price": "Цена продаваемой работы должна быть положительной."
            })

    def __str__(self):
        return self.title


class Inquiry(models.Model):
    """Запрос пользователя о покупке художественной работы."""

    artwork = models.ForeignKey(
        Artwork,
        on_delete=models.PROTECT,
        related_name="inquiries",
        verbose_name="Работа",
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="inquiries",
        verbose_name="Владелец",
    )
    message = models.TextField("Сообщение")
    created_at = models.DateTimeField(
        "Дата создания",
        auto_now_add=True,
    )

    class Meta:
        """Настройки модели запроса о покупке."""

        verbose_name = "Запрос о покупке"
        verbose_name_plural = "Запросы о покупке"
        ordering = ["-created_at", "id"]

    def __str__(self):
        return f"Запрос №{self.pk}: {self.artwork}"
