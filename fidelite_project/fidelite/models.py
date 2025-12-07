from django.db import models

class Client(models.Model):
    name = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=20, unique=True)
    registration_date = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.phone_number})"


class Commande(models.Model):
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='commandes')
    date = models.DateTimeField()
    plats = models.TextField()  # exemple : "Sushi Roll, Miso Soup"
    montant = models.FloatField()
    canal = models.CharField(max_length=50, default='whatsapp')

    def __str__(self):
        return f"Commande {self.id} - {self.client.name} - {self.montant} MAD"


class Recommandation(models.Model):
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='recommandations')
    type_offre = models.CharField(max_length=50)
    valeur = models.FloatField()
    titre = models.CharField(max_length=150)
    message = models.TextField()
    valid_until = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    canal = models.CharField(max_length=50, default='API')

    def __str__(self):
        return f"Offre {self.titre} ({self.client.name})"
