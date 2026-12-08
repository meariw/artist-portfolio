"""Маршруты API портфолио."""

from rest_framework.routers import DefaultRouter

from .views import ArtworkViewSet, InquiryViewSet, TechniqueViewSet

router = DefaultRouter()
router.register("artworks", ArtworkViewSet)
router.register("techniques", TechniqueViewSet)
router.register("inquiries", InquiryViewSet, basename="inquiry")

urlpatterns = router.urls
