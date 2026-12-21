from import_export import fields, resources

from .models import Movie


class MovieResource(resources.ModelResource):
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

    class Meta:
        model = Movie
        fields = (
            "id",
            "title",
            "genre_names",
            "year",
            "duration_min",
            "is_series",
            "archived",
            "review_total",
        )
        export_order = fields

    def dehydrate_genre_names(self, movie):
        genres = movie.genres.order_by("name").values_list("name", flat=True)
        return ", ".join(genres)

    def dehydrate_review_total(self, movie):
        return getattr(movie, "export_review_total", movie.reviews.count())