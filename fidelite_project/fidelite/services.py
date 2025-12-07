from datetime import datetime, timedelta
from django.db.models import Avg
from .models import Commande

def analyser_client(client):
    commandes = client.commandes.order_by('-date')
    if not commandes.exists():
        return {
            "segment": "nouveau",
            "panier_moyen": 0.0,
            "recence_jours": None,
            "frequence_mois": 0.0,
            "plat_pref": None,
        }

    # Panier moyen
    panier_moyen = commandes.aggregate(Avg("montant"))["montant__avg"] or 0.0

    # Récence
    derniere = commandes.first().date
    recence_jours = (datetime.now(derniere.tzinfo) - derniere).days

    # Fréquence approximative (nb commandes / nb mois)
    premiere = commandes.last().date
    nb_jours = max((derniere - premiere).days, 1)
    frequence_mois = len(commandes) / (nb_jours / 30.0)

    # Plat favori (naïf : le premier plat de la dernière commande)
    plat_pref = None
    try:
        plat_pref = commandes.first().plats.split(",")[0].strip()
    except Exception:
        plat_pref = None

    # Segmentation simple
    if recence_jours >= 30:
        segment = "inactif"
    elif frequence_mois >= 4:
        segment = "premium"
    else:
        segment = "fidèle"

    return {
        "segment": segment,
        "panier_moyen": round(panier_moyen, 2),
        "recence_jours": recence_jours,
        "frequence_mois": round(frequence_mois, 2),
        "plat_pref": plat_pref,
    }

def generer_offre(analytique):
    seg = analytique["segment"]
    plat = analytique["plat_pref"] or "plat préféré"

    if seg == "nouveau":
        return {
            "title": "Bienvenue 🎉",
            "message": "Profite de -10% sur ta 2e commande !",
            "value": 10, "type": "reduction", "valid_days": 7
        }
    if seg == "inactif":
        return {
            "title": "Tu nous manques 💛",
            "message": "Reviens découvrir nos nouveautés — -20% jusqu’à dimanche !",
            "value": 20, "type": "reduction", "valid_days": 7
        }
    if seg == "premium":
        return {
            "title": f"Merci, client premium 🌟",
            "message": f"Un bonus exclusif t’attend : -12% sur {plat} cette semaine !",
            "value": 12, "type": "reduction", "valid_days": 7
        }
    # fidèle
    return {
        "title": f"Découvre notre nouveau {plat} ✨",
        "message": f"Tu commandes souvent {plat} — profite de -15% cette semaine !",
        "value": 15, "type": "reduction", "valid_days": 7
    }

import os
import re
from datetime import datetime, timedelta
from openai import OpenAI  # ou ollama import Ollama si tu préfères

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def construire_prompt(client_data):
    """
    Construit un texte contextuel que le LLM utilisera pour générer l'offre.
    """
    name = client_data.get("name", "client")
    plat = client_data.get("plat_pref", "un plat favori")
    panier = client_data.get("panier_moyen", 0)
    recence = client_data.get("recence_jours", 0)
    segment = client_data.get("segment", "inconnu")

    contexte = (
        f"Client {name} segmenté comme {segment}. "
        f"Panier moyen : {panier} MAD. "
        f"Dernière commande : il y a {recence} jours. "
        f"Plat préféré : {plat}. "
        f"Génère une offre marketing courte et engageante pour WhatsApp, "
        f"avec un titre et un message clairs."
    )
    return contexte


def generer_offre_llm(analytique, client_name):
    prompt = construire_prompt({
        "name": client_name,
        **analytique
    })

    response = client.chat.completions.create(
        model="gpt-4o-mini",  # ou "mistral" si tu utilises Ollama
        messages=[
            {"role": "system", "content": "Tu es un expert en marketing pour restaurants."},
            {"role": "user", "content": prompt}
        ],
        max_tokens=120
    )

    texte = response.choices[0].message.content.strip()
    
    # Extraire le titre et le message via regex simple
    lines = texte.split("\n")
    titre = lines[0][:100] if lines else "Offre spéciale 🎁"
    message = " ".join(lines[1:]) if len(lines) > 1 else texte

    return {
        "title": titre,
        "message": message,
        "value": 15,   # valeur par défaut
        "type": "reduction",
        "valid_days": 7
    }
