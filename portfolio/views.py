"""Представления API каталога."""

from rest_framework.viewsets import ReadOnlyModelViewSet

from .models import Artwork, Technique
from .serializers import ArtworkSerializer, TechniqueSerializer


class TechniqueViewSet(ReadOnlyModelViewSet):
    """Просмотр техник."""

    queryset = Technique.objects.all()
    serializer_class = TechniqueSerializer


class ArtworkViewSet(ReadOnlyModelViewSet):
    """Просмотр художественных работ."""

    queryset = Artwork.objects.all()
    serializer_class = ArtworkSerializer
