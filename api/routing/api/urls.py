from django.urls import path

from routing.api.views import CorridorForecastView, HealthView, LocationSearchView, TripPlanView

urlpatterns = [
    path("health", HealthView.as_view()),
    path("locations", LocationSearchView.as_view()),
    path("trip-plans", TripPlanView.as_view()),
    path("corridor-forecast", CorridorForecastView.as_view()),
]
