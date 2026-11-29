from django.apps import AppConfig


class TallerConfig(AppConfig):
    # En el ejemplo original este valor estaba incompleto ('movies' en vez
    # de la ruta completa), lo que impide que Django encuentre la aplicacion.
    name = 'apps.taller'
    verbose_name = 'Taller'
