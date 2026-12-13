
from rest_framework import serializers

from .models import Booking


class BookingCreateSerializer(serializers.Serializer):
    tickets = serializers.IntegerField(min_value=1)


class BookingSerializer(serializers.ModelSerializer):
    event_name = serializers.CharField(
        source="event.name",
        read_only=True,
    )
    event_venue = serializers.CharField(
        source="event.venue",
        read_only=True,
    )
    event_date_time = serializers.DateTimeField(
        source="event.date_time",
        read_only=True,
    )

    class Meta:
        model = Booking
        fields = [
            "id",
            "event",
            "event_name",
            "event_venue",
            "event_date_time",
            "tickets",
            "unit_price",
            "total_price",
            "booked_at",
            "status",
        ]
        read_only_fields = fields
