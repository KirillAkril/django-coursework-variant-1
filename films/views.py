from rest_framework import filters, mixins, permissions, viewsets
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.exceptions import ValidationError
from rest_framework import filters, mixins, permissions, status, viewsets
from .models import Movie, Review
from .serializers import MovieSerializer, ReviewSerializer
from .pagination import MoviePagination
from .filters import MovieFilter
from django.utils import timezone
from rest_framework.decorators import action
from rest_framework.response import Response

class IsStaffOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return bool(request.user and request.user.is_staff)

class MovieViewSet(mixins.CreateModelMixin, viewsets.ReadOnlyModelViewSet):
    queryset = Movie.objects.prefetch_related("genres").all()
    serializer_class = MovieSerializer
    permission_classes = [IsStaffOrReadOnly]
    pagination_class = MoviePagination
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_class = MovieFilter
    search_fields = ["title"]
    
    def get_queryset(self):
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
    def create_reviews(self, request, pk=None):
        movie = self.get_object()
        serializer = ReviewSerializer(
            data={**request.data, "movie": movie.pk},
            context=self.get_serializer_context(),
        )
        serializer.is_valid(raise_exception=True)
        serializer.save(owner=request.user)

        return Response(serializer.data, status=status.HTTP_201_CREATED)
class ReviewViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Review.objects.filter(owner=self.request.user).select_related(
            "movie",
            "owner",
        )

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)