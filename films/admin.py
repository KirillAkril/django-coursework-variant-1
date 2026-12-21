from django.contrib import admin
from django.db.models import Count
from import_export.admin import ImportExportMixin
from simple_history.admin import SimpleHistoryAdmin

from .models import Movie
from .resources import MovieResource


@admin.register(Movie)
class MovieAdmin(ImportExportMixin, SimpleHistoryAdmin):
    resource_classes = [MovieResource]
    list_filter = ("year", "archived", "is_series")

    def get_export_queryset(self, request):
        queryset = super().get_export_queryset(request)
        return (
            queryset.prefetch_related("genres")
            .annotate(export_review_total=Count("reviews"))
            .order_by("title", "pk")
        )