"""Punto de entrada WSGI del proyecto TallerControl."""
import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'tallercontrol.settings')

application = get_wsgi_application()
