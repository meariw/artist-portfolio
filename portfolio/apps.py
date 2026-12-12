"""Конфигурация приложения художественного портфолио."""

from django.apps import AppConfig


class PortfolioConfig(AppConfig):
    """Настройки приложения portfolio."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "portfolio"
