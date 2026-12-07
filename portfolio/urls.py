"""Маршруты API портфолио."""

from rest_framework.routers import DefaultRouter

from .views import ArtworkViewSet, TechniqueViewSet

router = DefaultRouter()
router.register("artworks", ArtworkViewSet)
router.register("techniques", TechniqueViewSet)

urlpatterns = router.urls
