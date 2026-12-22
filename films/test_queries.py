"""Тесты сложных ORM-запросов каталога."""
from django.test import TestCase
from django.utils import timezone

from .models import Movie
from .queries import long_movies_or_recent_series, series_or_current_premieres

class MovieQQueryTests(TestCase):
    """Проверяет запросы, составленные с помощью Q."""
    def make_movie(self, title, year, duration_min, is_series=False, archived=False):
        """Создаёт фильм с заданными характеристиками."""
        return Movie.objects.create(
            title=title,
            year=year,
            duration_min=duration_min,
            is_series=is_series,
            archived=archived,
        )
    def test_long_movies_or_recent_series_excludes_archived(self):
        """Проверяет длительные фильмы и новые сериалы."""
        long_movie = self.make_movie(
            "Длинный фильм", 2020, 120
        )
        recent_series = self.make_movie(
            "Новый сериал", 2021, 50, is_series=True
        )
        archived_movie = self.make_movie(
            "Архивный фильм", 2020, 120, archived=True
        )

        result_ids = set(
            long_movies_or_recent_series().values_list("id", flat=True)
        )

        self.assertSetEqual(
            result_ids,
            {long_movie.id, recent_series.id},
        )
        self.assertNotIn(archived_movie.id, result_ids)
    def test_series_or_current_premieres_excludes_short_works(self):
        """Исключает короткие работы и фильмы вне периода."""
        current_year = timezone.now().year

        premiere = self.make_movie(
            "Премьера", current_year, 100
        )
        series = self.make_movie(
            "Сериал", current_year - 1, 100, is_series=True
        )
        short_movie = self.make_movie(
            "Короткий фильм", current_year, 45
        )
        old_series = self.make_movie(
            "Старый сериал", 2019, 100, is_series=True
        )

        result_ids = set(
            series_or_current_premieres().values_list("id", flat=True)
        )

        self.assertSetEqual(
            result_ids,
            {premiere.id, series.id},
        )
        self.assertNotIn(short_movie.id, result_ids)
        self.assertNotIn(old_series.id, result_ids)
