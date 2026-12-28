from django.urls import path
from .views import plan_routes

urlpatterns = [
    path("routes/", plan_routes, name="plan-routes"),
]
