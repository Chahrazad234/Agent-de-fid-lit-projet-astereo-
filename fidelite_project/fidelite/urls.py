from django.urls import path
from .views import generate_offer

urlpatterns = [
    path('api/fidelite/generate_offer/', generate_offer),
]
