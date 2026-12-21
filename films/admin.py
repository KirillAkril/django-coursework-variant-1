from django.contrib import admin
from simple_history.admin import SimpleHistoryAdmin

from .models import Movie


@admin.register(Movie)
class MovieAdmin(SimpleHistoryAdmin):
    pass