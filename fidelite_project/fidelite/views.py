import re
from datetime import datetime, timedelta
from django.conf import settings
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .models import Client, Recommandation
from .services import analyser_client, generer_offre_llm  # 🔹 Nouveau import

def verify_api_key(request):
    key = request.headers.get("X-API-KEY")
    return key and key == settings.FIDELITE_API_KEY


@api_view(["POST"])
def generate_offer(request):
    # 🔹 1. Vérification de la clé API
    if not verify_api_key(request):
        return Response({"error": "Unauthorized"}, status=status.HTTP_401_UNAUTHORIZED)

    # 🔹 2. Lecture et validation du numéro
    phone = request.data.get("phone_number")
    if not phone or not re.match(r"^\+212\d{9}$", phone):
        return Response({"error": "Numéro invalide. Format attendu : +212XXXXXXXXX"}, status=400)

    # 🔹 3. Recherche du client dans la base
    try:
        client = Client.objects.get(phone_number=phone)
    except Client.DoesNotExist:
        return Response({"error": "Client not found"}, status=404)

    # 🔹 4. Analyse comportementale
    analytique = analyser_client(client)

    # 🔹 5. Génération d’offre via LLM
    offre = generer_offre_llm(analytique, client.name)

    # 🔹 6. Définition de la validité
    valid_until = datetime.now().date() + timedelta(days=offre["valid_days"])

    # 🔹 7. Journalisation de l’offre
    Recommandation.objects.create(
        client=client,
        type_offre=offre["type"],
        valeur=offre["value"],
        titre=offre["title"],
        message=offre["message"],
        valid_until=valid_until
    )

    # 🔹 8. Réponse JSON structurée
    return Response({
        "offer": {
            "title": offre["title"],
            "message": offre["message"],
            "valid_until": valid_until.strftime("%Y-%m-%d"),
            "value": offre["value"],
            "type": offre["type"]
        }
    }, status=200)
