from rest_framework import serializers
from django.utils import timezone
from .models import Genre, Movie, Review


class GenreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genre
        fields = ["id", "name"]


class MovieSerializer(serializers.ModelSerializer):
    genres = GenreSerializer(many=True, read_only=True)
    year = serializers.IntegerField(min_value=1888)
    duration_min = serializers.IntegerField(min_value=1)

    def validate_year(self, value):
        current_year = timezone.localdate().year
        if value > current_year:
            raise serializers.ValidationError(
                f"Год выпуска не может быть позже {current_year}."
            )
        return value

    class Meta:
        model = Movie
        fields = [
            "id",
            "title",
            "genres",
            "year",
            "duration_min",
            "is_series",
            "archived",
        ]


class ReviewSerializer(serializers.ModelSerializer):
    owner = serializers.PrimaryKeyRelatedField(read_only=True)
    rating = serializers.IntegerField(min_value=1, max_value=10)
    class Meta:
        model = Review
        fields = ["id", "movie", "owner", "rating", "text", "created_at"]
        read_only_fields = ["id", "owner", "created_at"]