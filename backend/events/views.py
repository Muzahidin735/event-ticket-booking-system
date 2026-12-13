
from django.utils import timezone

from rest_framework import generics, permissions, status, serializers
from rest_framework.filters import SearchFilter
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError
from django.db.models.deletion import ProtectedError

from .models import Event
from .serializers import EventSerializer, EventFilterSerializer
from django.db import transaction
from django.shortcuts import get_object_or_404

class UpcomingEventListView(generics.ListAPIView):
    serializer_class = EventSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [SearchFilter]
    search_fields = ["name", "venue", "category"]

    def get_queryset(self):
        filter_serializer = EventFilterSerializer(
            data=self.request.query_params
        )
        filter_serializer.is_valid(raise_exception=True)

        filters = filter_serializer.validated_data

        queryset = Event.objects.filter(
            date_time__gt=timezone.now()
        ).order_by("date_time")

        if "start_date" in filters:
            queryset = queryset.filter(
                date_time__date__gte=filters["start_date"]
            )

        if "end_date" in filters:
            queryset = queryset.filter(
                date_time__date__lte=filters["end_date"]
            )

        if "min_price" in filters:
            queryset = queryset.filter(
                ticket_price__gte=filters["min_price"]
            )

        if "max_price" in filters:
            queryset = queryset.filter(
                ticket_price__lte=filters["max_price"]
            )

        return queryset


class EventCreateView(generics.CreateAPIView):
    queryset = Event.objects.all()
    serializer_class = EventSerializer
    permission_classes = [permissions.IsAdminUser]


class EventDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Event.objects.all()
    serializer_class = EventSerializer

    def get_permissions(self):
        if self.request.method in ["GET", "HEAD", "OPTIONS"]:
            return [permissions.IsAuthenticated()]

        return [permissions.IsAdminUser()]

    def perform_destroy(self, instance):
        try:
            instance.delete()
        except ProtectedError:
            raise ValidationError(
                {
                    "detail": (
                        "Cannot delete an event that has existing bookings."
                    )
                }
            )



class AddEventSeatsView(generics.GenericAPIView):
    queryset = Event.objects.all()
    permission_classes = [permissions.IsAdminUser]

    class InputSerializer(serializers.Serializer):
        seats = serializers.IntegerField(min_value=1)

    def post(self, request, *args, **kwargs):
        input_serializer = self.InputSerializer(data=request.data)
        input_serializer.is_valid(raise_exception=True)

        seats_to_add = input_serializer.validated_data["seats"]

        with transaction.atomic():
            event = get_object_or_404(
                Event.objects.select_for_update(),
                id=self.kwargs["pk"],
            )

            event.available_seats += seats_to_add
            event.save(
                update_fields=["available_seats", "updated_at"]
            )

        return Response(
            {
                "message": "Seats added successfully.",
                "event_id": event.id,
                "available_seats": event.available_seats,
            },
            status=status.HTTP_200_OK,
        )
