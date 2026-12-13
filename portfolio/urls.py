"""Маршруты API портфолио."""

from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import (
    ArtworkViewSet,
    InquiryViewSet,
    TechniqueArtworksView,
    TechniqueViewSet,
)

router = DefaultRouter()
router.register("artworks", ArtworkViewSet)
router.register("techniques", TechniqueViewSet)
router.register("inquiries", InquiryViewSet, basename="inquiry")

urlpatterns = [
    path(
        "techniques/<int:technique_id>/artworks/",
        TechniqueArtworksView.as_view(),
        name="technique-artworks",
    ),
] + router.urls
