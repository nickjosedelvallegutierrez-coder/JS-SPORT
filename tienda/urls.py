# Archivo generado automáticamente
# tienda/urls.py

from django.urls import path
from . import views

app_name = 'tienda'

urlpatterns = [
    # Página principal
    path('', views.index, name='index'),
    
    # Productos
    path('productos/', views.lista_productos, name='lista_productos'),
    path('producto/<slug:slug>/', views.detalle_producto, name='detalle_producto'),
    path('categoria/<slug:slug>/', views.productos_por_categoria, name='productos_por_categoria'),
    path('marca/<int:marca_id>/', views.productos_por_marca, name='productos_por_marca'),
    path('buscar/', views.buscar_productos, name='buscar_productos'),
    
    # Carrito
    path('carrito/', views.ver_carrito, name='ver_carrito'),
    path('carrito/agregar/<int:producto_id>/', views.agregar_al_carrito, name='agregar_al_carrito'),
    path('carrito/actualizar/<int:item_id>/', views.actualizar_carrito, name='actualizar_carrito'),
    path('carrito/eliminar/<int:item_id>/', views.eliminar_del_carrito, name='eliminar_del_carrito'),
    
    # Checkout
    path('checkout/', views.checkout, name='checkout'),
    path('pedido/confirmacion/<str:numero_pedido>/', views.confirmacion_pedido, name='confirmacion_pedido'),
    
    # Pedidos del usuario
    path('mis-pedidos/', views.mis_pedidos, name='mis_pedidos'),
    path('pedido/<str:numero_pedido>/', views.detalle_pedido, name='detalle_pedido'),
    
    # Reseñas
    path('producto/<int:producto_id>/resena/', views.agregar_resena, name='agregar_resena'),
    
    # Páginas informativas
    path('sobre-nosotros/', views.sobre_nosotros, name='sobre_nosotros'),
    path('contacto/', views.contacto, name='contacto'),
    path('preguntas-frecuentes/', views.preguntas_frecuentes, name='preguntas_frecuentes'),
    path('envios-devoluciones/', views.envios_devoluciones, name='envios_devoluciones'),
    path('terminos-condiciones/', views.terminos_condiciones, name='terminos_condiciones'),
    path('politica-privacidad/', views.politica_privacidad, name='politica_privacidad'),
]