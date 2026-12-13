from django.test import TestCase

# Create your tests here.

from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from events.models import Event
from .models import Booking

from rest_framework import status
from rest_framework.test import APIClient, APITestCase

from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from django.db import close_old_connections
from django.test import TransactionTestCase

class BookingModelTests(TestCase):
    def setUp(self):
        User = get_user_model()

        self.user = User.objects.create_user(
            username="bookinguser",
            email="booking@example.com",
            password="StrongPass123!",
        )

        self.event = Event.objects.create(
            event_code="BOOK101",
            name="Music Festival",
            venue="Delhi Stadium",
            category="Music",
            date_time=timezone.now() + timedelta(days=10),
            ticket_price=Decimal("500.00"),
            available_seats=100,
        )

    def test_booking_can_be_created(self):
        booking = Booking.objects.create(
            user=self.user,
            event=self.event,
            tickets=2,
            unit_price=Decimal("500.00"),
            total_price=Decimal("1000.00"),
        )

        self.assertEqual(booking.user, self.user)
        self.assertEqual(booking.event, self.event)
        self.assertEqual(booking.tickets, 2)
        self.assertEqual(booking.total_price, Decimal("1000.00"))

    def test_booking_status_defaults_to_confirmed(self):
        booking = Booking.objects.create(
            user=self.user,
            event=self.event,
            tickets=1,
            unit_price=Decimal("500.00"),
            total_price=Decimal("500.00"),
        )

        self.assertEqual(booking.status, "confirmed")

    def test_booking_has_booking_timestamp(self):
        booking = Booking.objects.create(
            user=self.user,
            event=self.event,
            tickets=1,
            unit_price=Decimal("500.00"),
            total_price=Decimal("500.00"),
        )

        self.assertIsNotNone(booking.booked_at)


class EventBookingAPITests(APITestCase):
    def setUp(self):
        User = get_user_model()

        self.user = User.objects.create_user(
            username="ticketuser",
            email="ticket@example.com",
            password="StrongPass123!",
        )

        self.event = Event.objects.create(
            event_code="API101",
            name="Python Conference",
            venue="Delhi Stadium",
            category="Technology",
            date_time=timezone.now() + timedelta(days=10),
            ticket_price=Decimal("500.00"),
            available_seats=10,
        )

        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

        self.url = f"/api/events/{self.event.id}/book/"

    def test_user_can_book_tickets(self):
        response = self.client.post(
            self.url,
            {"tickets": 2},
            format="json",
        )

        self.assertEqual(response.status_code, 201)

        self.event.refresh_from_db()
        self.assertEqual(self.event.available_seats, 8)

        booking = Booking.objects.get(user=self.user, event=self.event)

        self.assertEqual(booking.tickets, 2)
        self.assertEqual(booking.unit_price, Decimal("500.00"))
        self.assertEqual(booking.total_price, Decimal("1000.00"))
        self.assertEqual(booking.status, Booking.Status.CONFIRMED)

    def test_booking_rejected_when_tickets_exceed_available_seats(self):
        response = self.client.post(
            self.url,
            {"tickets": 11},
            format="json",
        )

        self.assertEqual(response.status_code, 400)

        self.event.refresh_from_db()
        self.assertEqual(self.event.available_seats, 10)
        self.assertEqual(Booking.objects.count(), 0)

    def test_booking_rejected_for_zero_or_negative_tickets(self):
        for tickets in [0, -2]:
            response = self.client.post(
                self.url,
                {"tickets": tickets},
                format="json",
            )

            self.assertEqual(response.status_code, 400)

        self.event.refresh_from_db()
        self.assertEqual(self.event.available_seats, 10)
        self.assertEqual(Booking.objects.count(), 0)

    def test_booking_rejected_for_past_event(self):
        self.event.date_time = timezone.now() - timedelta(days=1)
        self.event.save(update_fields=["date_time"])

        response = self.client.post(
            self.url,
            {"tickets": 1},
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Booking.objects.count(), 0)

        self.event.refresh_from_db()
        self.assertEqual(self.event.available_seats, 10)

    def test_unauthenticated_user_cannot_book(self):
        self.client.force_authenticate(user=None)

        response = self.client.post(
            self.url,
            {"tickets": 1},
            format="json",
        )

        self.assertEqual(response.status_code, 401)
        self.assertEqual(Booking.objects.count(), 0)


    def test_booking_preserves_ticket_price_at_time_of_booking(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            self.url,
            {"tickets": 2},
            format="json",
        )

        self.assertEqual(response.status_code, 201)

        booking = Booking.objects.get(id=response.data["id"])
        original_price = self.event.ticket_price

        self.event.ticket_price = original_price + 100
        self.event.save(update_fields=["ticket_price"])

        booking.refresh_from_db()

        self.assertEqual(booking.unit_price, original_price)
        self.assertEqual(booking.total_price, original_price * 2)



    def test_user_can_book_exactly_all_remaining_seats(self):
        response = self.client.post(
            self.url,
            {"tickets": 10},
            format="json",
        )

        self.assertEqual(response.status_code, 201)

        self.event.refresh_from_db()
        self.assertEqual(self.event.available_seats, 0)

        booking = Booking.objects.get(
            user=self.user,
            event=self.event,
        )
        self.assertEqual(booking.tickets, 10)
        self.assertEqual(booking.total_price, Decimal("5000.00"))


    def test_booking_rejected_when_tickets_field_is_missing(self):
        response = self.client.post(
            self.url,
            {},
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Booking.objects.count(), 0)

        self.event.refresh_from_db()
        self.assertEqual(self.event.available_seats, 10)


    def test_booking_rejected_for_non_integer_tickets(self):
        response = self.client.post(
            self.url,
            {"tickets": "invalid"},
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Booking.objects.count(), 0)

        self.event.refresh_from_db()
        self.assertEqual(self.event.available_seats, 10)


    def test_booking_nonexistent_event_returns_404(self):
        response = self.client.post(
            "/api/events/999999/book/",
            {"tickets": 1},
            format="json",
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(Booking.objects.count(), 0)


class MyBookingsAPITests(APITestCase):
    def setUp(self):
        User = get_user_model()

        self.user1 = User.objects.create_user(
            username="historyuser1",
            email="history1@example.com",
            password="StrongPass123!",
        )

        self.user2 = User.objects.create_user(
            username="historyuser2",
            email="history2@example.com",
            password="StrongPass123!",
        )

        self.event = Event.objects.create(
            event_code="HISTORY101",
            name="Music Festival",
            venue="Delhi Stadium",
            category="Music",
            date_time=timezone.now() + timedelta(days=10),
            ticket_price=Decimal("500.00"),
            available_seats=100,
        )

        self.booking1 = Booking.objects.create(
            user=self.user1,
            event=self.event,
            tickets=2,
            unit_price=Decimal("500.00"),
            total_price=Decimal("1000.00"),
        )

        self.booking2 = Booking.objects.create(
            user=self.user2,
            event=self.event,
            tickets=3,
            unit_price=Decimal("500.00"),
            total_price=Decimal("1500.00"),
        )

        self.client = APIClient()

    def test_user_can_view_own_bookings(self):
        self.client.force_authenticate(user=self.user1)

        response = self.client.get("/api/bookings/me/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["id"], self.booking1.id)

    def test_user_cannot_view_other_users_bookings(self):
        self.client.force_authenticate(user=self.user1)

        response = self.client.get("/api/bookings/me/")

        returned_booking_ids = [
            booking["id"] for booking in response.data
        ]

        self.assertNotIn(self.booking2.id, returned_booking_ids)

    def test_unauthenticated_user_cannot_view_bookings(self):
        response = self.client.get("/api/bookings/me/")

        self.assertEqual(response.status_code, 401)


class BookingCancellationAPITests(APITestCase):
    def setUp(self):
        User = get_user_model()

        self.user1 = User.objects.create_user(
            username="canceluser1",
            email="cancel1@example.com",
            password="StrongPass123!",
        )

        self.user2 = User.objects.create_user(
            username="canceluser2",
            email="cancel2@example.com",
            password="StrongPass123!",
        )

        self.event = Event.objects.create(
            event_code="CANCEL101",
            name="Music Festival",
            venue="Delhi Stadium",
            category="Music",
            date_time=timezone.now() + timedelta(days=10),
            ticket_price=Decimal("500.00"),
            available_seats=8,
        )

        self.booking = Booking.objects.create(
            user=self.user1,
            event=self.event,
            tickets=2,
            unit_price=Decimal("500.00"),
            total_price=Decimal("1000.00"),
        )

        self.client = APIClient()
        self.url = f"/api/bookings/{self.booking.id}/cancel/"

    def test_owner_can_cancel_booking(self):
        self.client.force_authenticate(user=self.user1)

        response = self.client.post(self.url)

        self.assertEqual(response.status_code, 200)

        self.booking.refresh_from_db()
        self.event.refresh_from_db()

        self.assertEqual(
            self.booking.status,
            Booking.Status.CANCELLED,
        )
        self.assertEqual(self.event.available_seats, 10)

    def test_user_cannot_cancel_another_users_booking(self):
        self.client.force_authenticate(user=self.user2)

        response = self.client.post(self.url)

        self.assertEqual(response.status_code, 404)

        self.booking.refresh_from_db()
        self.event.refresh_from_db()

        self.assertEqual(
            self.booking.status,
            Booking.Status.CONFIRMED,
        )
        self.assertEqual(self.event.available_seats, 8)

    def test_booking_cannot_be_cancelled_twice(self):
        self.client.force_authenticate(user=self.user1)

        first_response = self.client.post(self.url)
        second_response = self.client.post(self.url)

        self.assertEqual(first_response.status_code, 200)
        self.assertEqual(second_response.status_code, 400)

        self.event.refresh_from_db()
        self.assertEqual(self.event.available_seats, 10)

    def test_booking_cannot_be_cancelled_after_event_starts(self):
        self.event.date_time = timezone.now() - timedelta(hours=1)
        self.event.save(update_fields=["date_time"])

        self.client.force_authenticate(user=self.user1)

        response = self.client.post(self.url)

        self.assertEqual(response.status_code, 400)

        self.booking.refresh_from_db()
        self.event.refresh_from_db()

        self.assertEqual(
            self.booking.status,
            Booking.Status.CONFIRMED,
        )
        self.assertEqual(self.event.available_seats, 8)

    def test_unauthenticated_user_cannot_cancel_booking(self):
        response = self.client.post(self.url)

        self.assertEqual(response.status_code, 401)

        
    def test_cancelled_booking_remains_in_booking_history(self):
        self.client.force_authenticate(user=self.user1)

        response = self.client.post(self.url)

        self.assertEqual(response.status_code, 200)

        history_response = self.client.get("/api/bookings/me/")

        self.assertEqual(history_response.status_code, 200)
        self.assertEqual(len(history_response.data), 1)

        cancelled_booking = history_response.data[0]

        self.assertEqual(cancelled_booking["id"], self.booking.id)
        self.assertEqual(cancelled_booking["status"], Booking.Status.CANCELLED)
        self.assertEqual(cancelled_booking["tickets"], 2)
        self.assertEqual(
            Decimal(str(cancelled_booking["unit_price"])),
            Decimal("500.00"),
        )
        self.assertEqual(
            Decimal(str(cancelled_booking["total_price"])),
            Decimal("1000.00"),
        )


    def test_cancelling_nonexistent_booking_returns_404(self):
        self.client.force_authenticate(user=self.user1)

        response = self.client.post("/api/bookings/999999/cancel/")

        self.assertEqual(response.status_code, 404)

        self.event.refresh_from_db()
        self.assertEqual(self.event.available_seats, 8)

    def test_booking_can_be_cancelled_before_event_starts(self):
        self.event.date_time = timezone.now() + timedelta(seconds=30)
        self.event.save(update_fields=["date_time"])

        self.client.force_authenticate(user=self.user1)

        response = self.client.post(self.url)

        self.assertEqual(response.status_code, 200)

        self.booking.refresh_from_db()
        self.event.refresh_from_db()

        self.assertEqual(
            self.booking.status,
            Booking.Status.CANCELLED,
        )
        self.assertEqual(self.event.available_seats, 10)



class ConcurrentBookingTests(TransactionTestCase):
    reset_sequences = True

    def setUp(self):
        User = get_user_model()

        self.user1 = User.objects.create_user(
            username="concurrentuser1",
            email="concurrent1@example.com",
            password="StrongPass123!",
        )

        self.user2 = User.objects.create_user(
            username="concurrentuser2",
            email="concurrent2@example.com",
            password="StrongPass123!",
        )

        self.event = Event.objects.create(
            event_code="CONCURRENT101",
            name="Concurrency Test Event",
            venue="Delhi Stadium",
            category="Technology",
            date_time=timezone.now() + timedelta(days=10),
            ticket_price=Decimal("500.00"),
            available_seats=1,
        )

        self.url = f"/api/events/{self.event.id}/book/"

    def make_booking_request(self, user, barrier):
        close_old_connections()

        try:
            client = APIClient()
            client.force_authenticate(user=user)

            barrier.wait(timeout=10)

            return client.post(
                self.url,
                {"tickets": 1},
                format="json",
            )
        finally:
            close_old_connections()

    def test_concurrent_bookings_cannot_oversell_event(self):
        barrier = Barrier(2)

        with ThreadPoolExecutor(max_workers=2) as executor:
            future1 = executor.submit(
                self.make_booking_request,
                self.user1,
                barrier,
            )

            future2 = executor.submit(
                self.make_booking_request,
                self.user2,
                barrier,
            )

            responses = [
                future1.result(timeout=20),
                future2.result(timeout=20),
            ]

        status_codes = sorted(
            response.status_code for response in responses
        )

        self.assertEqual(status_codes, [201, 400])

        self.event.refresh_from_db()

        self.assertEqual(self.event.available_seats, 0)
        self.assertEqual(
            Booking.objects.filter(
                event=self.event,
                status=Booking.Status.CONFIRMED,
            ).count(),
            1,
        )
