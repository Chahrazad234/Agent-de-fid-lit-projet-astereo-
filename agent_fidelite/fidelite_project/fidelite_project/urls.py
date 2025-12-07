from django.contrib import admin
from django.urls import path, include
from fidelite.admin import dashboard_site 

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('fidelite.urls')),  # on relie les routes de l'app fidélité
    path('dashboard/', dashboard_site.urls),
    path('admin/stats/', dashboard_site.stats_view),
]
