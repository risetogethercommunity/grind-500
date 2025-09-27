# leader/dsa/apps.py

from django.apps import AppConfig

class DsaConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'dsa'

    def ready(self):
        import dsa.signals # Import the signals file