"""Сериализаторы каталога художественных работ."""

from rest_framework import serializers

from .models import Artwork, Technique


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
