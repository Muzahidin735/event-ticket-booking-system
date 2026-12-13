from django.test import TestCase

# Create your tests here.

import pytest
from decimal import Decimal
from django.utils import timezone

from events.models import Event


@pytest.mark.django_db
def test_event_can_be_created():
    event = Event.objects.create(
        event_code="EVT001",
        name="Python Conference",
        venue="New Delhi",
        category="Technology",
        date_time=timezone.now() + timezone.timedelta(days=30),
        ticket_price=Decimal("999.00"),
        available_seats=100,
    )

    assert event.name == "Python Conference"
    assert event.event_code == "EVT001"
    assert event.ticket_price == Decimal("999.00")
    assert event.available_seats == 100


@pytest.mark.django_db
def test_event_code_must_be_unique():
    Event.objects.create(
        event_code="EVT001",
        name="Python Conference",
        venue="New Delhi",
        category="Technology",
        date_time=timezone.now() + timezone.timedelta(days=30),
        ticket_price=Decimal("999.00"),
        available_seats=100,
    )

    with pytest.raises(Exception):
        Event.objects.create(
            event_code="EVT001",
            name="Django Conference",
            venue="Mumbai",
            category="Technology",
            date_time=timezone.now() + timezone.timedelta(days=60),
            ticket_price=Decimal("499.00"),
            available_seats=50,
        )


@pytest.mark.django_db
def test_event_available_seats_cannot_be_negative():
    event = Event(
        event_code="EVT002",
        name="Django Conference",
        venue="Mumbai",
        category="Technology",
        date_time=timezone.now() + timezone.timedelta(days=30),
        ticket_price=Decimal("499.00"),
        available_seats=-1,
    )

    with pytest.raises(Exception):
        event.full_clean()



from datetime import timedelta
from rest_framework import status
from rest_framework.test import APIClient
from django.utils import timezone

EVENTS_URL = "/api/events/"


@pytest.mark.django_db
def test_authenticated_user_can_view_upcoming_events():
    from django.contrib.auth import get_user_model

    User = get_user_model()
    user = User.objects.create_user(
        username="eventuser",
        password="StrongPass123!",
    )

    Event.objects.create(
        event_code="UPCOMING01",
        name="Upcoming Conference",
        venue="Delhi",
        category="Technology",
        date_time=timezone.now() + timedelta(days=10),
        ticket_price=Decimal("500.00"),
        available_seats=100,
    )

    client = APIClient()
    client.force_authenticate(user=user)

    response = client.get(EVENTS_URL)

    assert response.status_code == status.HTTP_200_OK
    assert len(response.data) == 1
    assert response.data[0]["name"] == "Upcoming Conference"


@pytest.mark.django_db
def test_past_events_are_not_returned():
    from django.contrib.auth import get_user_model

    User = get_user_model()
    user = User.objects.create_user(
        username="eventuser",
        password="StrongPass123!",
    )

    Event.objects.create(
        event_code="PAST001",
        name="Past Conference",
        venue="Delhi",
        category="Technology",
        date_time=timezone.now() - timedelta(days=2),
        ticket_price=Decimal("500.00"),
        available_seats=100,
    )

    client = APIClient()
    client.force_authenticate(user=user)

    response = client.get(EVENTS_URL)

    assert response.status_code == status.HTTP_200_OK
    assert len(response.data) == 0


@pytest.mark.django_db
def test_unauthenticated_user_cannot_view_events():
    client = APIClient()

    response = client.get(EVENTS_URL)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APIClient, APITestCase

from .models import Event


class EventSearchFilterTests(APITestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user(
            username="searchuser",
            email="search@example.com",
            password="StrongPass123!"
        )

        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

        now = timezone.now()

        self.event1 = Event.objects.create(
            event_code="MUSIC101",
            name="Rock Music Festival",
            venue="Delhi Stadium",
            category="Music",
            date_time=now + timedelta(days=5),
            ticket_price=Decimal("500.00"),
            available_seats=100,
        )

        self.event2 = Event.objects.create(
            event_code="TECH101",
            name="Technology Conference",
            venue="Noida Convention Centre",
            category="Technology",
            date_time=now + timedelta(days=10),
            ticket_price=Decimal("1500.00"),
            available_seats=50,
        )

        self.event3 = Event.objects.create(
            event_code="ART101",
            name="Art Exhibition",
            venue="Delhi Art Gallery",
            category="Art",
            date_time=now + timedelta(days=20),
            ticket_price=Decimal("800.00"),
            available_seats=30,
        )

    def test_search_events_by_name(self):
        response = self.client.get(
            "/api/events/?search=Rock Music"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["event_code"], "MUSIC101")

    def test_search_events_by_venue(self):
        response = self.client.get(
            "/api/events/?search=Noida"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["event_code"], "TECH101")

    def test_search_events_by_category(self):
        response = self.client.get(
            "/api/events/?search=Art"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["event_code"], "ART101")

    def test_filter_events_by_date_range(self):
        start_date = (timezone.now() + timedelta(days=8)).date()
        end_date = (timezone.now() + timedelta(days=15)).date()

        response = self.client.get(
            f"/api/events/?start_date={start_date}&end_date={end_date}"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["event_code"], "TECH101")

    def test_filter_events_by_price_range(self):
        response = self.client.get(
            "/api/events/?min_price=600&max_price=1000"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["event_code"], "ART101")

    
    def test_invalid_start_date_is_rejected(self):
        response = self.client.get(
            "/api/events/?start_date=not-a-date"
        )
        self.assertEqual(response.status_code, 400)

    def test_invalid_minimum_price_is_rejected(self):
        response = self.client.get(
            "/api/events/?min_price=invalid"
        )
        self.assertEqual(response.status_code, 400)

    def test_invalid_maximum_price_is_rejected(self):
        response = self.client.get(
            "/api/events/?max_price=invalid"
        )
        self.assertEqual(response.status_code, 400)

    def test_start_date_after_end_date_is_rejected(self):
        response = self.client.get(
            "/api/events/?start_date=2027-05-20&end_date=2027-05-10"
        )
        self.assertEqual(response.status_code, 400)

    def test_minimum_price_greater_than_maximum_price_is_rejected(self):
        response = self.client.get(
            "/api/events/?min_price=1500&max_price=500"
        )
        self.assertEqual(response.status_code, 400)




class EventCreationAPITests(APITestCase):
    def setUp(self):
        User = get_user_model()

        self.regular_user = User.objects.create_user(
            username="regularuser",
            email="regular@example.com",
            password="StrongPass123!",
        )

        self.admin_user = User.objects.create_user(
            username="eventadmin",
            email="admin@example.com",
            password="StrongPass123!",
            is_staff=True,
        )

        self.url = "/api/events/create/"

        self.event_data = {
            "event_code": "NEW101",
            "name": "Python Conference",
            "venue": "Delhi Convention Centre",
            "category": "Technology",
            "date_time": (
                timezone.now() + timedelta(days=15)
            ).isoformat(),
            "ticket_price": "1200.00",
            "available_seats": 100,
        }

        self.client = APIClient()

    def test_admin_can_create_event(self):
        self.client.force_authenticate(user=self.admin_user)

        response = self.client.post(
            self.url,
            self.event_data,
            format="json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertTrue(
            Event.objects.filter(event_code="NEW101").exists()
        )

    def test_regular_user_cannot_create_event(self):
        self.client.force_authenticate(user=self.regular_user)

        response = self.client.post(
            self.url,
            self.event_data,
            format="json",
        )

        self.assertEqual(response.status_code, 403)
        self.assertFalse(
            Event.objects.filter(event_code="NEW101").exists()
        )

    def test_unauthenticated_user_cannot_create_event(self):
        response = self.client.post(
            self.url,
            self.event_data,
            format="json",
        )

        self.assertEqual(response.status_code, 401)
        self.assertFalse(
            Event.objects.filter(event_code="NEW101").exists()
        )

        
    def test_admin_cannot_create_event_with_negative_ticket_price(self):
        self.client.force_authenticate(user=self.admin_user)

        invalid_data = self.event_data.copy()
        invalid_data["ticket_price"] = "-100.00"

        response = self.client.post(
            self.url,
            invalid_data,
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertFalse(
            Event.objects.filter(event_code="NEW101").exists()
        )

    
    def test_admin_cannot_create_event_with_negative_available_seats(self):
        self.client.force_authenticate(user=self.admin_user)

        invalid_data = self.event_data.copy()
        invalid_data["available_seats"] = -5

        response = self.client.post(
            self.url,
            invalid_data,
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertFalse(
            Event.objects.filter(event_code="NEW101").exists()
        )


    def test_admin_cannot_create_event_with_duplicate_event_code(self):
        Event.objects.create(
            event_code="NEW101",
            name="Existing Event",
            venue="Delhi Stadium",
            category="Technology",
            date_time=timezone.now() + timedelta(days=5),
            ticket_price=Decimal("500.00"),
            available_seats=50,
        )

        self.client.force_authenticate(user=self.admin_user)

        response = self.client.post(
            self.url,
            self.event_data,
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            Event.objects.filter(event_code="NEW101").count(),
            1,
        )


    def test_admin_cannot_create_event_with_missing_required_fields(self):
        self.client.force_authenticate(user=self.admin_user)

        required_fields = [
            "event_code",
            "name",
            "venue",
            "category",
            "date_time",
            "ticket_price",
            "available_seats",
        ]

        for field in required_fields:
            invalid_data = self.event_data.copy()
            invalid_data.pop(field)

            response = self.client.post(
                self.url,
                invalid_data,
                format="json",
            )

            self.assertEqual(
                response.status_code,
                400,
                f"Expected 400 when {field} is missing.",
            )

        self.assertEqual(Event.objects.count(), 0)


    def test_admin_cannot_create_event_with_invalid_date_time(self):
        self.client.force_authenticate(user=self.admin_user)

        invalid_data = self.event_data.copy()
        invalid_data["date_time"] = "not-a-valid-date"

        response = self.client.post(
            self.url,
            invalid_data,
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertFalse(
            Event.objects.filter(event_code="NEW101").exists()
        )


    def test_admin_can_create_free_event(self):
        self.client.force_authenticate(user=self.admin_user)

        free_event_data = self.event_data.copy()
        free_event_data["ticket_price"] = "0.00"

        response = self.client.post(
            self.url,
            free_event_data,
            format="json",
        )

        self.assertEqual(response.status_code, 201)

        event = Event.objects.get(event_code="NEW101")
        self.assertEqual(event.ticket_price, Decimal("0.00"))



class EventUpdateDeleteAPITests(APITestCase):
    def setUp(self):
        User = get_user_model()

        self.admin_user = User.objects.create_user(
            username="updateadmin",
            email="updateadmin@example.com",
            password="StrongPass123!",
            is_staff=True,
        )

        self.regular_user = User.objects.create_user(
            username="updateuser",
            email="updateuser@example.com",
            password="StrongPass123!",
        )

        self.event = Event.objects.create(
            event_code="UPDATE101",
            name="Original Event",
            venue="Delhi Stadium",
            category="Music",
            date_time=timezone.now() + timedelta(days=10),
            ticket_price=Decimal("500.00"),
            available_seats=100,
        )

        self.url = f"/api/events/{self.event.id}/"
        self.client = APIClient()



    def test_admin_can_view_event_details(self):
        self.client.force_authenticate(user=self.admin_user)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["name"], "Original Event")

    def test_regular_user_can_view_event_details(self):
        self.client.force_authenticate(user=self.regular_user)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["name"], "Original Event")

    def test_unauthenticated_user_cannot_view_event_details(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 401)

    def test_admin_can_update_event(self):
        self.client.force_authenticate(user=self.admin_user)

        response = self.client.patch(
            self.url,
            {"name": "Updated Event"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)

        self.event.refresh_from_db()
        self.assertEqual(self.event.name, "Updated Event")

    def test_regular_user_cannot_update_event(self):
        self.client.force_authenticate(user=self.regular_user)

        response = self.client.patch(
            self.url,
            {"name": "Unauthorized Update"},
            format="json",
        )

        self.assertEqual(response.status_code, 403)

        self.event.refresh_from_db()
        self.assertEqual(self.event.name, "Original Event")

    def test_admin_can_delete_event(self):
        self.client.force_authenticate(user=self.admin_user)

        response = self.client.delete(self.url)

        self.assertEqual(response.status_code, 204)
        self.assertFalse(
            Event.objects.filter(id=self.event.id).exists()
        )

    def test_regular_user_cannot_delete_event(self):
        self.client.force_authenticate(user=self.regular_user)

        response = self.client.delete(self.url)

        self.assertEqual(response.status_code, 403)
        self.assertTrue(
            Event.objects.filter(id=self.event.id).exists()
        )

    
    def test_admin_cannot_delete_event_with_existing_bookings(self):
        from bookings.models import Booking

        Booking.objects.create(
            user=self.admin_user,
            event=self.event,
            tickets=2,
            unit_price=self.event.ticket_price,
            total_price=self.event.ticket_price * 2,
        )

        self.client.force_authenticate(user=self.admin_user)

        response = self.client.delete(self.url)

        self.assertEqual(response.status_code, 400)
        self.assertTrue(
            Event.objects.filter(id=self.event.id).exists()
        )


    def test_admin_cannot_update_event_with_negative_ticket_price(self):
        self.client.force_authenticate(user=self.admin_user)

        response = self.client.patch(
            self.url,
            {"ticket_price": "-100.00"},
            format="json",
        )

        self.assertEqual(response.status_code, 400)

        self.event.refresh_from_db()
        self.assertEqual(
            self.event.ticket_price,
            Decimal("500.00"),
        )


    def test_admin_cannot_update_event_with_negative_available_seats(self):
        self.client.force_authenticate(user=self.admin_user)

        response = self.client.patch(
            self.url,
            {"available_seats": -5},
            format="json",
        )

        self.assertEqual(response.status_code, 400)

        self.event.refresh_from_db()
        self.assertEqual(self.event.available_seats, 100)


    def test_admin_cannot_update_event_with_duplicate_event_code(self):
        Event.objects.create(
            event_code="EXISTING101",
            name="Another Event",
            venue="Delhi Stadium",
            category="Music",
            date_time=timezone.now() + timedelta(days=5),
            ticket_price=Decimal("700.00"),
            available_seats=50,
        )

        self.client.force_authenticate(user=self.admin_user)

        response = self.client.patch(
            self.url,
            {"event_code": "EXISTING101"},
            format="json",
        )

        self.assertEqual(response.status_code, 400)

        self.event.refresh_from_db()
        self.assertEqual(self.event.event_code, "UPDATE101")



    def test_admin_cannot_update_event_with_invalid_date_time(self):
        self.client.force_authenticate(user=self.admin_user)

        response = self.client.patch(
            self.url,
            {"date_time": "invalid-date"},
            format="json",
        )

        self.assertEqual(response.status_code, 400)

        self.event.refresh_from_db()
        self.assertEqual(
            self.event.date_time,
            self.event.date_time,
        )
        original_date_time = self.event.date_time
        self.assertEqual(self.event.date_time, original_date_time)



    def test_admin_put_requires_all_required_fields(self):
        self.client.force_authenticate(user=self.admin_user)

        response = self.client.put(
            self.url,
            {"name": "Incomplete Update"},
            format="json",
        )

        self.assertEqual(response.status_code, 400)

        self.event.refresh_from_db()
        self.assertEqual(self.event.name, "Original Event")


    def test_unauthenticated_user_cannot_update_event(self):
        response = self.client.patch(
            self.url,
            {"name": "Unauthorized Update"},
            format="json",
        )

        self.assertEqual(response.status_code, 401)

        self.event.refresh_from_db()
        self.assertEqual(self.event.name, "Original Event")


    def test_unauthenticated_user_cannot_delete_event(self):
        response = self.client.delete(self.url)

        self.assertEqual(response.status_code, 401)

        self.assertTrue(
            Event.objects.filter(id=self.event.id).exists()
        )


class AddEventSeatsAPITests(APITestCase):
    def setUp(self):
        User = get_user_model()

        self.admin_user = User.objects.create_user(
            username="seatsadmin",
            email="seatsadmin@example.com",
            password="StrongPass123!",
            is_staff=True,
        )

        self.regular_user = User.objects.create_user(
            username="seatsuser",
            email="seatsuser@example.com",
            password="StrongPass123!",
        )

        self.event = Event.objects.create(
            event_code="SEATS101",
            name="Music Festival",
            venue="Delhi Stadium",
            category="Music",
            date_time=timezone.now() + timedelta(days=10),
            ticket_price=Decimal("500.00"),
            available_seats=100,
        )

        self.url = f"/api/events/{self.event.id}/add-seats/"
        self.client = APIClient()

    def test_admin_can_add_seats(self):
        self.client.force_authenticate(user=self.admin_user)

        response = self.client.post(
            self.url,
            {"seats": 50},
            format="json",
        )

        self.assertEqual(response.status_code, 200)

        self.event.refresh_from_db()
        self.assertEqual(self.event.available_seats, 150)

    def test_regular_user_cannot_add_seats(self):
        self.client.force_authenticate(user=self.regular_user)

        response = self.client.post(
            self.url,
            {"seats": 50},
            format="json",
        )

        self.assertEqual(response.status_code, 403)

        self.event.refresh_from_db()
        self.assertEqual(self.event.available_seats, 100)

    def test_unauthenticated_user_cannot_add_seats(self):
        response = self.client.post(
            self.url,
            {"seats": 50},
            format="json",
        )

        self.assertEqual(response.status_code, 401)

    def test_zero_or_negative_seats_are_rejected(self):
        self.client.force_authenticate(user=self.admin_user)

        for seats in [0, -5]:
            response = self.client.post(
                self.url,
                {"seats": seats},
                format="json",
            )

            self.assertEqual(response.status_code, 400)

        self.event.refresh_from_db()
        self.assertEqual(self.event.available_seats, 100)

    def test_non_integer_seats_are_rejected(self):
        self.client.force_authenticate(user=self.admin_user)

        response = self.client.post(
            self.url,
            {"seats": "invalid"},
            format="json",
        )

        self.assertEqual(response.status_code, 400)

        self.event.refresh_from_db()
        self.assertEqual(self.event.available_seats, 100)

    
    def test_admin_can_add_seats_multiple_times(self):
        self.client.force_authenticate(user=self.admin_user)

        first_response = self.client.post(
            self.url,
            {"seats": 20},
            format="json",
        )

        second_response = self.client.post(
            self.url,
            {"seats": 30},
            format="json",
        )

        self.assertEqual(first_response.status_code, 200)
        self.assertEqual(second_response.status_code, 200)

        self.event.refresh_from_db()
        self.assertEqual(self.event.available_seats, 150)


        
    def test_adding_seats_to_nonexistent_event_returns_404(self):
        self.client.force_authenticate(user=self.admin_user)

        response = self.client.post(
            "/api/events/999999/add-seats/",
            {"seats": 50},
            format="json",
        )

        self.assertEqual(response.status_code, 404)

