"""Корневые URL-маршруты проекта."""
from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from films.views import MovieViewSet, ReviewViewSet

router = DefaultRouter()
router.register("movies", MovieViewSet, basename="movie")
router.register("reviews", ReviewViewSet, basename="review")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api-auth/", include("rest_framework.urls")),
    path("api/", include(router.urls)),
]
