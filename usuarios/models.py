from django.db import models

# Create your models here.
# usuarios/models.py

from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class Perfil(models.Model):
    """Perfil extendido de usuario"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='perfil')
    
    # Información personal
    telefono = models.CharField(max_length=20, blank=True)
    fecha_nacimiento = models.DateField(blank=True, null=True)
    
    # Dirección predeterminada
    direccion = models.CharField(max_length=300, blank=True)
    ciudad = models.CharField(max_length=100, blank=True)
    departamento = models.CharField(max_length=100, blank=True)
    codigo_postal = models.CharField(max_length=10, blank=True)
    
    # Imagen de perfil
    imagen = models.ImageField(upload_to='perfiles/', blank=True, null=True)
    
    # Configuración
    recibir_notificaciones = models.BooleanField(default=True)
    recibir_ofertas = models.BooleanField(default=True)
    
    # Control
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Perfil'
        verbose_name_plural = 'Perfiles'
    
    def __str__(self):
        return f"Perfil de {self.user.username}"
    
    @property
    def nombre_completo(self):
        """Retorna el nombre completo del usuario"""
        return f"{self.user.first_name} {self.user.last_name}".strip() or self.user.username
    
    @property
    def tiene_direccion(self):
        """Verifica si tiene dirección completa"""
        return all([self.direccion, self.ciudad, self.departamento])


# Señales para crear/actualizar perfil automáticamente
@receiver(post_save, sender=User)
def crear_perfil_usuario(sender, instance, created, **kwargs):
    """Crea un perfil cuando se crea un usuario"""
    if created:
        Perfil.objects.create(user=instance)

@receiver(post_save, sender=User)
def guardar_perfil_usuario(sender, instance, **kwargs):
    """Guarda el perfil cuando se guarda el usuario"""
    if hasattr(instance, 'perfil'):
        instance.perfil.save()