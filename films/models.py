"""Модели каталога фильмов и отзывов."""
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone
from simple_history.models import HistoricalRecords

def validate_movie_year(value):
    """Проверяет год выпуска фильма."""

    current_year = timezone.localdate().year
    if not 1888 <= value <= current_year:
        raise ValidationError(
            f"Год выпуска должен быть от 1888 до {current_year}."
        )

class Genre(models.Model):
    """Жанр фильма или сериала."""

    name = models.CharField("Название", max_length=80, unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "жанр"
        verbose_name_plural = "Жанры"

    def __str__(self):
        return self.name

class Movie(models.Model):
    """Фильм или сериал каталога."""

    title = models.CharField("Название", max_length=200)
    genres = models.ManyToManyField(
        Genre,
        related_name="movies",
        verbose_name="Жанры",
    )
    year = models.PositiveSmallIntegerField(
    "Год выпуска",
    validators=[validate_movie_year],
    )
    duration_min = models.PositiveSmallIntegerField(
    "Продолжительность, мин",
    validators=[MinValueValidator(1)],
    )
    is_series = models.BooleanField("Сериал", default=False)
    archived = models.BooleanField("В архиве", default=False)
    history = HistoricalRecords()
    class Meta:
        ordering = ["title", "id"]
        verbose_name = "фильм или сериал"
        verbose_name_plural = "Фильмы и сериалы"

    def __str__(self):
        return f"{self.title} ({self.year})"

class Review(models.Model):
    """Отзыв пользователя о фильме."""

    movie = models.ForeignKey(
        Movie,
        on_delete=models.PROTECT,
        related_name="reviews",
        verbose_name="Фильм",
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reviews",
        verbose_name="Автор",
    )
    rating = models.PositiveSmallIntegerField(
    "Оценка",
    validators=[MinValueValidator(1), MaxValueValidator(10)],
    )
    text = models.TextField("Текст")
    created_at = models.DateTimeField("Создан", auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "отзыв"
        verbose_name_plural = "Отзывы"

    def __str__(self):
        return f"{self.owner} — {self.movie}: {self.rating}/10"
