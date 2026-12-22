from django.contrib import admin
from django.db.models import Count
from import_export.admin import ExportMixin
from simple_history.admin import SimpleHistoryAdmin

from .models import Genre, Movie, Review
from .resources import MovieResource


class ReviewInline(admin.TabularInline):
    model = Review
    extra = 0
    fields = ("owner", "rating", "text", "created_at")
    readonly_fields = ("created_at",)

@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)
@admin.register(Movie)
class MovieAdmin(ExportMixin, SimpleHistoryAdmin):
    resource_classes = [MovieResource]

    list_filter = ("year", "archived", "is_series")
    search_fields = ("title", "genres__name")
    list_display = (
        "title",
        "year",
        "duration_min",
        "is_series",
        "archived",
        "review_total",
    )

    fieldsets = (
        ("Карточка", {"fields": ("title", "genres")}),
        (
            "Параметры показа",
            {"fields": ("year", "duration_min", "is_series", "archived")},
        ),
    )
    inlines = (ReviewInline,)

    @admin.display(description="Количество отзывов")
    def review_total(self, obj):
        return obj.reviews.count()

    def get_export_queryset(self, request):
        queryset = super().get_export_queryset(request)
        return (
            queryset.prefetch_related("genres")
            .annotate(export_review_total=Count("reviews"))
            .order_by("title", "pk")
        )