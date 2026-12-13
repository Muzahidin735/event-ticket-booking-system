from django.shortcuts import render

# Create your views here.

from django.db import transaction
from django.utils import timezone
from django.shortcuts import get_object_or_404

from rest_framework import generics, permissions, status
from rest_framework.response import Response

from events.models import Event
from .models import Booking
from .serializers import BookingCreateSerializer

from .serializers import BookingCreateSerializer, BookingSerializer

class EventBookingCreateView(generics.GenericAPIView):
    """
    Allow authenticated users to book tickets for upcoming events.
    """

    serializer_class = BookingCreateSerializer
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, event_id):
        input_serializer = self.get_serializer(data=request.data)
        input_serializer.is_valid(raise_exception=True)

        tickets = input_serializer.validated_data["tickets"]

        with transaction.atomic():
            event = get_object_or_404(
                Event.objects.select_for_update(),
                id=event_id,
            )

            if event.date_time <= timezone.now():
                return Response(
                    {"detail": "Cannot book tickets for an event that has started."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            if tickets > event.available_seats:
                return Response(
                    {"detail": "Not enough seats available."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            unit_price = event.ticket_price
            total_price = unit_price * tickets

            booking = Booking.objects.create(
                user=request.user,
                event=event,
                tickets=tickets,
                unit_price=unit_price,
                total_price=total_price,
            )

            event.available_seats -= tickets
            event.save(update_fields=["available_seats", "updated_at"])

        return Response(
            {
                "id": booking.id,
                "event": event.id,
                "tickets": booking.tickets,
                "unit_price": booking.unit_price,
                "total_price": booking.total_price,
                "booked_at": booking.booked_at,
                "status": booking.status,
            },
            status=status.HTTP_201_CREATED,
        )



class MyBookingsListView(generics.ListAPIView):
    """
    Return bookings belonging only to the authenticated user.
    """

    serializer_class = BookingSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Booking.objects.filter(
            user=self.request.user
        ).select_related("event")



class BookingCancellationView(generics.GenericAPIView):
    """
    Allow users to cancel their own bookings before the event starts.
    """

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, booking_id):
        with transaction.atomic():
            booking = get_object_or_404(
                Booking.objects.select_for_update(),
                id=booking_id,
                user=request.user,
            )

            if booking.status == Booking.Status.CANCELLED:
                return Response(
                    {"detail": "This booking has already been cancelled."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            event = Event.objects.select_for_update().get(
                id=booking.event_id
            )

            if event.date_time <= timezone.now():
                return Response(
                    {"detail": "Cannot cancel a booking after the event has started."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            booking.status = Booking.Status.CANCELLED
            booking.save(update_fields=["status"])

            event.available_seats += booking.tickets
            event.save(update_fields=["available_seats", "updated_at"])

        return Response(
            {
                "message": "Booking cancelled successfully.",
                "booking_id": booking.id,
                "status": booking.status,
                "available_seats": event.available_seats,
            },
            status=status.HTTP_200_OK,
        )
