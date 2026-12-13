
from django.urls import path

from .views import (UpcomingEventListView, 
                    EventCreateView, 
                    EventDetailView,
                    AddEventSeatsView)


urlpatterns = [
    path("", UpcomingEventListView.as_view(), name="upcoming-events"),
    path("create/", EventCreateView.as_view(), name="event-create"),
    path("<int:pk>/", EventDetailView.as_view(), name="event-detail"),
    path(
        "<int:pk>/add-seats/",
        AddEventSeatsView.as_view(),
        name="add-event-seats",
    ),
]
