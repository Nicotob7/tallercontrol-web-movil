"""
Configuracion del proyecto TallerControl.

Adaptado del proyecto de ejemplo "simple-crud-django" entregado en clases.
Cambios principales respecto del ejemplo: se usa Django 5.2 en lugar de
Django 1.11, la clave secreta y el modo de depuracion se leen desde
variables de entorno, y la localizacion se ajusta a Chile.
"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# La clave queda fuera del codigo. El valor por defecto solo sirve para
# el despliegue local de desarrollo.
SECRET_KEY = os.environ.get(
    'TALLERCONTROL_SECRET_KEY',
    'clave-solo-para-desarrollo-local-no-usar-en-produccion',
)

# En desarrollo local DEBUG queda en True. En produccion se apaga
# definiendo TALLERCONTROL_DEBUG=0.
DEBUG = os.environ.get('TALLERCONTROL_DEBUG', '1') == '1'

ALLOWED_HOSTS = ['127.0.0.1', 'localhost']

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'widget_tweaks',
    # Aplicacion propia del taller
    'apps.taller',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'tallercontrol.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.template.context_processors.media',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'tallercontrol.wsgi.application'

# Base de datos. Para el despliegue local se usa SQLite, que no necesita
# instalar un motor aparte. La propuesta final usa PostgreSQL y solo
# cambia este bloque.
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

# Localizacion para Chile
LANGUAGE_CODE = 'es-cl'
TIME_ZONE = 'America/Santiago'
USE_I18N = True
USE_TZ = True

STATIC_URL = '/static/'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# El login es la pagina de inicio del sistema
LOGIN_URL = '/'
