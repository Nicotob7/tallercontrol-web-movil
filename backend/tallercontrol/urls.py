"""Rutas principales del proyecto TallerControl."""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    # Rutas de la aplicacion del taller
    path('', include('apps.taller.urls')),
]

# Servir las fotos subidas durante el desarrollo local.
# En produccion esto lo hace el servidor web, no Django.
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
