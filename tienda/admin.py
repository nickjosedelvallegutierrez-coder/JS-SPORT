from django.contrib import admin

# Register your models here.
# tienda/admin.py

from django.contrib import admin
from .models import (
    Categoria, Marca, Producto, Talla, 
    Carrito, ItemCarrito, Pedido, DetallePedido, Resena
)

@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'activo', 'fecha_creacion']
    list_filter = ['activo']
    search_fields = ['nombre']
    prepopulated_fields = {'slug': ('nombre',)}

@admin.register(Marca)
class MarcaAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'activo']
    list_filter = ['activo']
    search_fields = ['nombre']

class TallaInline(admin.TabularInline):
    model = Talla
    extra = 3

@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'marca', 'categoria', 'precio', 'precio_oferta', 'destacado', 'nuevo', 'activo']
    list_filter = ['categoria', 'marca', 'genero', 'destacado', 'nuevo', 'activo']
    search_fields = ['nombre', 'descripcion']
    prepopulated_fields = {'slug': ('nombre',)}
    list_editable = ['precio', 'precio_oferta', 'destacado', 'activo']
    inlines = [TallaInline]
    
    fieldsets = (
        ('Información Básica', {
            'fields': ('nombre', 'slug', 'descripcion', 'marca', 'categoria', 'genero')
        }),
        ('Precios', {
            'fields': ('precio', 'precio_oferta')
        }),
        ('Características', {
            'fields': ('color', 'material', 'peso')
        }),
        ('Imágenes', {
            'fields': ('imagen_principal', 'imagen_2', 'imagen_3', 'imagen_4')
        }),
        ('Control', {
            'fields': ('destacado', 'nuevo', 'activo')
        }),
    )

@admin.register(Talla)
class TallaAdmin(admin.ModelAdmin):
    list_display = ['producto', 'talla', 'stock', 'activo']
    list_filter = ['activo', 'producto__categoria']
    search_fields = ['producto__nombre']
    list_editable = ['stock', 'activo']

class ItemCarritoInline(admin.TabularInline):
    model = ItemCarrito
    extra = 0
    readonly_fields = ['fecha_agregado']

@admin.register(Carrito)
class CarritoAdmin(admin.ModelAdmin):
    list_display = ['usuario', 'fecha_creacion', 'total_items', 'subtotal', 'activo']
    list_filter = ['activo', 'fecha_creacion']
    search_fields = ['usuario__username', 'usuario__email']
    inlines = [ItemCarritoInline]
    readonly_fields = ['fecha_creacion']

class DetallePedidoInline(admin.TabularInline):
    model = DetallePedido
    extra = 0
    readonly_fields = ['subtotal']

@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ['numero_pedido', 'usuario', 'nombre_completo', 'total', 'estado', 'metodo_pago', 'fecha_pedido']
    list_filter = ['estado', 'metodo_pago', 'fecha_pedido']
    search_fields = ['numero_pedido', 'usuario__username', 'nombre_completo', 'email']
    readonly_fields = ['numero_pedido', 'fecha_pedido', 'fecha_actualizacion']
    list_editable = ['estado']
    inlines = [DetallePedidoInline]
    
    fieldsets = (
        ('Información del Pedido', {
            'fields': ('numero_pedido', 'usuario', 'estado', 'metodo_pago')
        }),
        ('Información del Cliente', {
            'fields': ('nombre_completo', 'email', 'telefono')
        }),
        ('Dirección de Envío', {
            'fields': ('direccion', 'ciudad', 'departamento', 'codigo_postal')
        }),
        ('Totales', {
            'fields': ('subtotal', 'costo_envio', 'total')
        }),
        ('Adicional', {
            'fields': ('notas', 'fecha_pedido', 'fecha_actualizacion')
        }),
    )

@admin.register(Resena)
class ResenaAdmin(admin.ModelAdmin):
    list_display = ['usuario', 'producto', 'calificacion', 'verificado', 'fecha_creacion']
    list_filter = ['calificacion', 'verificado', 'fecha_creacion']
    search_fields = ['usuario__username', 'producto__nombre', 'comentario']
    list_editable = ['verificado']
    readonly_fields = ['fecha_creacion']