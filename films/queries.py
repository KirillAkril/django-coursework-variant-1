"""Сложные ORM-запросы к каталогу фильмов."""
from django.db.models import Q
from django.utils import timezone

from .models import Movie


def long_movies_or_recent_series():
    """Длинные фильмы или сериалы после 2020 года, кроме архивных."""
    return Movie.objects.filter(
        (
            Q(duration_min__gte=90)
            | (Q(is_series=True) & Q(year__gt=2020))
        )
        & ~Q(archived=True)
    ).order_by("title", "pk")


def series_or_current_premieres():
    """Сериалы или премьеры текущего года за 2020–текущий год,
    кроме коротких работ.
    """
    current_year = timezone.now().year

    return Movie.objects.filter(
        (
            Q(is_series=True)
            | Q(year=current_year)
        )
        & Q(year__gte=2020, year__lte=current_year)
        & ~Q(duration_min__lt=90)
    ).order_by("title", "pk")
