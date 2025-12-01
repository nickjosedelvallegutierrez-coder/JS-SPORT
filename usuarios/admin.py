from django.contrib import admin

# Register your models here.
# usuarios/admin.py

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import Perfil

class PerfilInline(admin.StackedInline):
    model = Perfil
    can_delete = False
    verbose_name_plural = 'Perfil'
    fk_name = 'user'

class UserAdmin(BaseUserAdmin):
    inlines = (PerfilInline,)
    list_display = ['username', 'email', 'first_name', 'last_name', 'is_staff', 'get_telefono']
    
    def get_telefono(self, obj):
        return obj.perfil.telefono if hasattr(obj, 'perfil') else '-'
    get_telefono.short_description = 'Teléfono'

# Re-registrar UserAdmin
admin.site.unregister(User)
admin.site.register(User, UserAdmin)

@admin.register(Perfil)
class PerfilAdmin(admin.ModelAdmin):
    list_display = ['user', 'telefono', 'ciudad', 'departamento', 'fecha_creacion']
    search_fields = ['user__username', 'user__email', 'telefono']
    list_filter = ['ciudad', 'departamento', 'recibir_notificaciones']
    readonly_fields = ['fecha_creacion', 'fecha_actualizacion']