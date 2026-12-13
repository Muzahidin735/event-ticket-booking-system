from django.contrib import admin

# Register your models here.
from django.contrib import admin

from .models import Event


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = (
        "event_code",
        "name",
        "category",
        "date_time",
        "ticket_price",
        "available_seats",
    )

    search_fields = ("event_code", "name", "venue", "category")

    list_filter = ("category", "date_time")

    ordering = ("date_time",)