"""Представления API каталога и личных отзывов."""

from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, mixins, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from .filters import MovieFilter
from .models import Movie, Review
from .pagination import MoviePagination
from .serializers import MovieSerializer, ReviewSerializer


class IsStaffOrReadOnly(permissions.BasePermission):
    """Разрешает чтение всем, а создание фильмов — только сотрудникам."""

    def has_permission(self, request, view):
        """Проверяет право на чтение или изменение каталога."""
        if request.method in permissions.SAFE_METHODS:
            return True
        return bool(request.user and request.user.is_staff)


# Наследование объединяет стандартные действия Django REST framework.
class MovieViewSet(  # pylint: disable=too-many-ancestors
    mixins.CreateModelMixin,
    viewsets.ReadOnlyModelViewSet,
):
    """Показывает фильмы, фильтрует их и разрешает сотрудникам создание."""

    queryset = Movie.objects.prefetch_related("genres").all()
    serializer_class = MovieSerializer
    permission_classes = [IsStaffOrReadOnly]
    pagination_class = MoviePagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_class = MovieFilter
    search_fields = ["title"]
    @action(
        detail=False,
        methods=["get"],
        url_path=r"year/(?P<year>\d{4})",
    )
    def by_year(self, request, year=None):
        """Возвращает фильмы выбранного года из аргумента URL."""
        movies = self.filter_queryset(self.get_queryset()).filter(year=year)
        page = self.paginate_queryset(movies)

        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(movies, many=True)
        return Response(serializer.data)
    def get_queryset(self):
        """Применяет фильтры длительности и логических параметров."""
        queryset = super().get_queryset()
        params = self.request.query_params

        if "min_duration" in params:
            try:
                min_duration = int(params["min_duration"])
            except ValueError as exc:
                raise ValidationError(
                    {"min_duration": "Введите целое число."}
                ) from exc

            queryset = queryset.filter(duration_min__gte=min_duration)

        for field in ("is_series", "archived"):
            if field in params:
                value = params[field].lower()
                if value not in {"true", "false"}:
                    raise ValidationError(
                        {field: "Допустимы значения true или false."}
                    )
                queryset = queryset.filter(**{field: value == "true"})

        return queryset.distinct()

    @action(detail=False, methods=["get"])
    def recent(self, request):
        """Возвращает фильмы, выпущенные в текущем году."""
        movies = self.filter_queryset(self.get_queryset()).filter(
            year=timezone.localdate().year
        )
        page = self.paginate_queryset(movies)

        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(movies, many=True)
        return Response(serializer.data)

    @action(
        detail=True,
        methods=["post"],
        url_path="create-reviews",
        permission_classes=[permissions.IsAuthenticated],
    )
    # DRF требует pk в сигнатуре действия; self.get_object() читает его из URL.
    def create_reviews(  # pylint: disable=unused-argument
        self,
        request,
        pk=None,
    ):
        """Создаёт отзыв вошедшего пользователя для фильма из URL."""
        movie = self.get_object()
        serializer = ReviewSerializer(
            data={**request.data, "movie": movie.pk},
            context=self.get_serializer_context(),
        )
        serializer.is_valid(raise_exception=True)
        serializer.save(owner=request.user)

        return Response(serializer.data, status=status.HTTP_201_CREATED)


# Эти миксины обеспечивают стандартные действия DRF для отзывов.
class ReviewViewSet(  # pylint: disable=too-many-ancestors
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    """Показывает, создаёт и удаляет отзывы текущего пользователя."""

    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Возвращает только отзывы текущего пользователя."""
        return Review.objects.filter(owner=self.request.user).select_related(
            "movie",
            "owner",
        )

    def perform_create(self, serializer):
        """Назначает текущего пользователя владельцем отзыва."""
        serializer.save(owner=self.request.user)
