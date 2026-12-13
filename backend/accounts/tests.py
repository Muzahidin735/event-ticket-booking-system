from django.test import TestCase

# Create your tests here.

import pytest

from django.contrib.auth import get_user_model

from rest_framework import status
from rest_framework.test import APIClient


User = get_user_model()

REGISTER_URL = "/api/auth/register"


@pytest.fixture
def api_client():
    return APIClient()


@pytest.mark.django_db
def test_user_can_register_successfully(api_client):
    payload = {
        "username": "john",
        "email": "john@example.com",
        "password": "StrongPass123!",
    }

    response = api_client.post(
        REGISTER_URL,
        payload,
        format="json",
    )

    assert response.status_code == status.HTTP_201_CREATED
    assert response.data["username"] == "john"
    assert response.data["email"] == "john@example.com"
    assert "password" not in response.data

    assert User.objects.filter(username="john").exists()


@pytest.mark.django_db
def test_registered_user_password_is_hashed(api_client):
    payload = {
        "username": "john",
        "email": "john@example.com",
        "password": "StrongPass123!",
    }

    api_client.post(REGISTER_URL, payload, format="json")

    user = User.objects.get(username="john")

    assert user.password != payload["password"]
    assert user.check_password(payload["password"])


@pytest.mark.django_db
def test_registration_rejects_duplicate_username(api_client):
    User.objects.create_user(
        username="john",
        email="existing@example.com",
        password="StrongPass123!",
    )

    payload = {
        "username": "john",
        "email": "john2@example.com",
        "password": "StrongPass123!",
    }

    response = api_client.post(
        REGISTER_URL,
        payload,
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert not User.objects.filter(email="john2@example.com").exists()


@pytest.mark.django_db
def test_registration_rejects_invalid_email(api_client):
    payload = {
        "username": "john",
        "email": "invalid-email",
        "password": "StrongPass123!",
    }

    response = api_client.post(
        REGISTER_URL,
        payload,
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert not User.objects.filter(username="john").exists()


@pytest.mark.django_db
def test_registration_rejects_weak_password(api_client):
    payload = {
        "username": "john",
        "email": "john@example.com",
        "password": "123",
    }

    response = api_client.post(
        REGISTER_URL,
        payload,
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert not User.objects.filter(username="john").exists()


@pytest.mark.django_db
def test_registration_requires_all_fields(api_client):
    payload = {
        "username": "john",
    }

    response = api_client.post(
        REGISTER_URL,
        payload,
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert not User.objects.filter(username="john").exists()



from rest_framework_simplejwt.tokens import RefreshToken


LOGIN_URL = "/api/auth/login"


@pytest.mark.django_db
def test_user_can_login_successfully(api_client):
    User.objects.create_user(
        username="john",
        email="john@example.com",
        password="StrongPass123!",
    )

    response = api_client.post(
        LOGIN_URL,
        {
            "username": "john",
            "password": "StrongPass123!",
        },
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK
    assert "access" in response.data
    assert "refresh" in response.data


@pytest.mark.django_db
def test_login_rejects_incorrect_password(api_client):
    User.objects.create_user(
        username="john",
        password="StrongPass123!",
    )

    response = api_client.post(
        LOGIN_URL,
        {
            "username": "john",
            "password": "WrongPassword123!",
        },
        format="json",
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
def test_login_rejects_nonexistent_user(api_client):
    response = api_client.post(
        LOGIN_URL,
        {
            "username": "unknown",
            "password": "StrongPass123!",
        },
        format="json",
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
def test_login_requires_credentials(api_client):
    response = api_client.post(
        LOGIN_URL,
        {},
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
