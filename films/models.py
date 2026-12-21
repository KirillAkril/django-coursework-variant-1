from django.conf import settings
from django.db import models
from simple_history.models import HistoricalRecords

class Genre(models.Model):
    name = models.CharField("Название", max_length=80, unique=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "жанр"
        verbose_name_plural = "Жанры"

    def __str__(self):
        return self.name


class Movie(models.Model):
    title = models.CharField("Название", max_length=200)
    genres = models.ManyToManyField(
        Genre,
        related_name="movies",
        verbose_name="Жанры",
    )
    year = models.PositiveSmallIntegerField("Год выпуска")
    duration_min = models.PositiveSmallIntegerField("Продолжительность, мин")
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
    rating = models.PositiveSmallIntegerField("Оценка")
    text = models.TextField("Текст")
    created_at = models.DateTimeField("Создан", auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        verbose_name = "отзыв"
        verbose_name_plural = "Отзывы"

    def __str__(self):
        return f"{self.owner} — {self.movie}: {self.rating}/10"