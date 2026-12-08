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
