"""Представления API портфолио."""

from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import mixins
from rest_framework.filters import SearchFilter
from rest_framework.permissions import IsAuthenticated
from rest_framework.viewsets import GenericViewSet, ReadOnlyModelViewSet

from .filters import ArtworkFilter
from .models import Artwork, Inquiry, Technique
from .pagination import ArtworkPagination
from .serializers import ArtworkSerializer, InquirySerializer, TechniqueSerializer


class TechniqueViewSet(ReadOnlyModelViewSet):
    """Просмотр техник."""

    queryset = Technique.objects.all()
    serializer_class = TechniqueSerializer


class ArtworkViewSet(ReadOnlyModelViewSet):
    """Просмотр художественных работ."""

    queryset = Artwork.objects.all()
    serializer_class = ArtworkSerializer
    pagination_class = ArtworkPagination
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_class = ArtworkFilter
    search_fields = ["title"]


class InquiryViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet,
):
    """Создание, просмотр и удаление личных запросов."""

    serializer_class = InquirySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """Возвращает запросы текущего пользователя."""
        return Inquiry.objects.filter(
            owner=self.request.user
        ).select_related("artwork")

    def perform_create(self, serializer):
        """Назначает текущего пользователя владельцем запроса."""
        serializer.save(owner=self.request.user)
