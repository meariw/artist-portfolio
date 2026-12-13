"""Сериализаторы приложения портфолио."""

from rest_framework import serializers

from .models import Artwork, Inquiry, Technique


class TechniqueSerializer(serializers.ModelSerializer):
    """Сериализатор техники."""

    class Meta:
        """Настройки сериализатора."""

        model = Technique
        fields = ["id", "name"]


class ArtworkSerializer(serializers.ModelSerializer):
    """Сериализатор художественной работы."""

    class Meta:
        """Настройки сериализатора."""

        model = Artwork
        fields = [
            "id",
            "title",
            "technique",
            "for_sale",
            "year",
            "price",
            "framed",
        ]

    def validate(self, attrs):
        """Проверяет сочетание цены и признака продажи."""
        for_sale = attrs.get(
            "for_sale",
            getattr(self.instance, "for_sale", False),
        )
        price = attrs.get(
            "price",
            getattr(self.instance, "price", None),
        )

        if for_sale and (price is None or price <= 0):
            raise serializers.ValidationError({
                "price": "Цена продаваемой работы должна быть положительной."
            })

        return attrs


class InquirySerializer(serializers.ModelSerializer):
    """Сериализатор запроса о покупке."""

    class Meta:
        """Настройки сериализатора."""

        model = Inquiry
        fields = ["id", "artwork", "message", "created_at"]

    def validate_artwork(self, value):
        """Проверяет доступность работы для покупки."""
        if not value.for_sale:
            raise serializers.ValidationError(
                "Эта работа не выставлена на продажу."
            )
        return value
