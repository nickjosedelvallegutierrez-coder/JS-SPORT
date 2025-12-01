# usuarios/apps.py

from django.apps import AppConfig

class UsuariosConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'usuarios'
    verbose_name = 'Usuarios y Perfiles'
    
    def ready(self):
        """Importar señales cuando la app esté lista"""
        import usuarios.models  # Esto activa las señales