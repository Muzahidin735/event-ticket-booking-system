# Create your models here.

from django.contrib.auth.models import AbstractUser  # type: ignore[import-not-found]

class User(AbstractUser):
    """
    Custom user model for the Event Ticket Booking System.

    Extends Django's built-in AbstractUser to retain
    standard authentication and permission functionality.
    """

    pass
