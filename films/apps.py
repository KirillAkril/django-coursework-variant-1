"""Настройки приложения каталога фильмов."""
from django.apps import AppConfig

class FilmsConfig(AppConfig):
    """Конфигурация приложения фильмов."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "films"
