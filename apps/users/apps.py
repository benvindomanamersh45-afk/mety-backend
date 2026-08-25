
from django.apps import AppConfig

class UsersConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'  # ← CORRETO
    name = 'apps.users'  # ← IMPORTANTE: namespace completo
