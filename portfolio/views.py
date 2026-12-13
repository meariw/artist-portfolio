"""Представления API портфолио."""
# pylint: disable=too-many-ancestors

from django.db.models.deletion import ProtectedError
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import mixins
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.filters import SearchFilter
from rest_framework.permissions import (
    DjangoModelPermissionsOrAnonReadOnly,
    IsAuthenticated,
)
from rest_framework.response import Response
from rest_framework.viewsets import (
    GenericViewSet,
    ModelViewSet,
    ReadOnlyModelViewSet,
)

from .filters import ArtworkFilter
from .models import Artwork, Inquiry, Technique
from .pagination import ArtworkPagination
from .serializers import ArtworkSerializer, InquirySerializer, TechniqueSerializer


class TechniqueViewSet(ReadOnlyModelViewSet):
    """Просмотр техник."""

    queryset = Technique.objects.all()
    serializer_class = TechniqueSerializer


class ArtworkViewSet(ModelViewSet):
    """Просмотр и управление художественными работами."""

    queryset = Artwork.objects.all()
    serializer_class = ArtworkSerializer
    permission_classes = [DjangoModelPermissionsOrAnonReadOnly]
    pagination_class = ArtworkPagination
    filter_backends = [DjangoFilterBackend, SearchFilter]
    filterset_class = ArtworkFilter
    search_fields = ["title"]

    def perform_destroy(self, instance):
        """Удаляет работу при отсутствии связанных запросов."""
        try:
            instance.delete()
        except ProtectedError as error:
            raise ValidationError({
                "detail": "Нельзя удалить работу со связанными запросами."
            }) from error

    @action(methods=["GET"], detail=False, url_path="for-sale")
    def for_sale(self, request):
        """Возвращает работы, выставленные на продажу."""
        queryset = self.get_queryset().filter(for_sale=True)

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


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
