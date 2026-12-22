"""Пагинация каталога фильмов."""
from rest_framework.pagination import PageNumberPagination

class MoviePagination(PageNumberPagination):
    """Настройки постраничного вывода фильмов."""

    page_size = 10
