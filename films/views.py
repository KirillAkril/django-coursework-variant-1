from rest_framework import mixins, permissions, viewsets

from .models import Movie, Review
from .serializers import MovieSerializer, ReviewSerializer
from .pagination import MoviePagination

class MovieViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Movie.objects.prefetch_related("genres").all()
    serializer_class = MovieSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = MoviePagination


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