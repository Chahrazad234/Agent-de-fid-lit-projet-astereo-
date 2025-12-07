from django.contrib import admin
from django.db.models import Count
from django.urls import path
from django.template.response import TemplateResponse
from .models import Client, Commande, Recommandation
from django.shortcuts import redirect


# =====================
# 🧱 Configuration Admin standard
# =====================

@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "phone_number", "registration_date")
    search_fields = ("name", "phone_number")


@admin.register(Commande)
class CommandeAdmin(admin.ModelAdmin):
    list_display = ("id", "client", "plats", "montant", "date", "canal")
    list_filter = ("canal",)
    search_fields = ("client__name", "plats")


@admin.register(Recommandation)
class RecommandationAdmin(admin.ModelAdmin):
    list_display = ("id", "client", "titre", "type_offre", "valeur", "valid_until", "created_at", "canal")
    search_fields = ("client__name", "titre")


# =====================
# 📊 Dashboard analytique
# =====================

class DashboardAdmin(admin.AdminSite):
    site_header = "Dashboard Fidélité"
    site_title = "Statistiques de Fidélité"
    index_title = "📊 Vue d'ensemble de la fidélité"

    # Autoriser uniquement le superuser
    def has_permission(self, request):
        return request.user.is_active and request.user.is_superuser

    # Rediriger /dashboard/ → /dashboard/stats/
    def index(self, request, extra_context=None):
        if not request.user.is_authenticated:
            return redirect('/admin/login/?next=/dashboard/stats/')
        return redirect('dashboard_admin:stats_view')

    # Routes personnalisées
    def get_urls(self):
        urls = super().get_urls()
        extra = [
            path('stats/', self.admin_view(self.stats_view), name="stats_view"),
            path('logout/', self.logout_view, name="logout_view"),  # ✅ ajout
        ]
        return extra + urls

    # Vue principale des stats
    def stats_view(self, request):
        total_clients = Client.objects.count()
        total_cmds = Commande.objects.count()
        total_offres = Recommandation.objects.count()
        top_plats = Commande.objects.values("plats").annotate(n=Count("id")).order_by("-n")[:5]

        context = dict(
            self.each_context(request),
            total_clients=total_clients,
            total_cmds=total_cmds,
            total_offres=total_offres,
            top_plats=top_plats,
            has_permission=True,
        )
        return TemplateResponse(request, "admin/stats.html", context)

    # ✅ Déconnexion propre et sécurisée
    def logout_view(self, request):
        logout(request)  # déconnecte l’utilisateur
        return redirect('/admin/login/')  # redirige vers la page de connexion


dashboard_site = DashboardAdmin(name="dashboard_admin")