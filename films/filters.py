import django_filters

from .models import Movie


class MovieFilter(django_filters.FilterSet):
    genre = django_filters.NumberFilter(field_name="genres__id")
    year = django_filters.NumberFilter(field_name="year")

    class Meta:
        model = Movie
        fields = ["genre", "year"]