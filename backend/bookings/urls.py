
from django.urls import path

from .views import EventBookingCreateView, MyBookingsListView, BookingCancellationView

urlpatterns = [
    path(
        "events/<int:event_id>/book/",
        EventBookingCreateView.as_view(),
        name="event-booking-create",
    ),
    path(
        "bookings/me/",
        MyBookingsListView.as_view(),
        name="my-bookings",
    ),
    path(
        "bookings/<int:booking_id>/cancel/",
        BookingCancellationView.as_view(),
        name="booking-cancel",
    ),
]
