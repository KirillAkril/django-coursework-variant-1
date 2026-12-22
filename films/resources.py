"""Настройки выгрузки каталога фильмов."""

from import_export import fields, resources

from .models import Movie


MOVIE_EXPORT_FIELDS = (
    "year",
    "duration_min",
    "is_series",
    "archived",
    "review_total",
)


class MovieResource(resources.ModelResource):
    """Подготавливает записи фильмов для выгрузки в Excel."""

    id = fields.Field(attribute="id", column_name="ID")
    title = fields.Field(attribute="title", column_name="Название")
    genre_names = fields.Field(column_name="Жанры")
    year = fields.Field(attribute="year", column_name="Год выпуска")
    duration_min = fields.Field(
        attribute="duration_min",
        column_name="Продолжительность, мин",
    )
    is_series = fields.Field(attribute="is_series", column_name="Сериал")
    archived = fields.Field(attribute="archived", column_name="В архиве")
    review_total = fields.Field(column_name="Количество отзывов")

    # Этот класс хранит настройки выгрузки и не содержит методов поведения.
    class Meta:  # pylint: disable=too-few-public-methods
        """Задаёт модель и порядок колонок выгрузки."""

        model = Movie
        fields = ("id", "title", "genre_names", *MOVIE_EXPORT_FIELDS)
        export_order = fields

    def dehydrate_genre_names(self, movie):
        """Возвращает названия жанров одной строкой."""
        genres = movie.genres.order_by("name").values_list("name", flat=True)
        return ", ".join(genres)

    def dehydrate_review_total(self, movie):
        """Возвращает число отзывов, используя готовую аннотацию."""
        review_total = getattr(movie, "export_review_total", None)
        if review_total is not None:
            return review_total
        return movie.reviews.count()
