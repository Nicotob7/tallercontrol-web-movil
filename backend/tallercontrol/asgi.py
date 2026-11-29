"""Punto de entrada ASGI del proyecto TallerControl."""
import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'tallercontrol.settings')

application = get_asgi_application()
