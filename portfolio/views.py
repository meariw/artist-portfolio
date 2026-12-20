"""Представления API портфолио."""
# pylint: disable=too-many-ancestors

from collections.abc import Mapping
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import generics, mixins, status
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.filters import SearchFilter
from rest_framework.permissions import (
    AllowAny,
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


class TechniqueArtworksView(generics.ListAPIView):
    """Просмотр работ выбранной художественной техники."""

    serializer_class = ArtworkSerializer
    permission_classes = [AllowAny]
    pagination_class = ArtworkPagination

    def get_queryset(self):
        """Отбирает работы по идентификатору техники из адреса."""
        technique = get_object_or_404(
            Technique,
            pk=self.kwargs["technique_id"],
        )

        return Artwork.objects.filter(technique=technique)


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
        """Возвращает работы на продажу с учётом минимального года."""
        queryset = self.get_queryset().filter(for_sale=True)

        year_min = request.query_params.get("year_min")

        if year_min is not None:
            try:
                year_min = int(year_min)
            except ValueError as error:
                raise ValidationError({
                    "year_min": "Год должен быть целым числом."
                }) from error

            queryset = queryset.filter(year__gte=year_min)

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(
        methods=["POST"],
        detail=True,
        url_path="create-inquiries",
        permission_classes=[IsAuthenticated],
        serializer_class=InquirySerializer,
    )
    def create_inquiries(self, request, **kwargs):
        """Создаёт запрос о покупке выбранной работы."""
        artwork = self.get_object()

        data = request.data

        if isinstance(data, Mapping):
            data = data.copy()
            data["artwork"] = artwork.pk

        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        serializer.save(owner=request.user)

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED,
        )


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
