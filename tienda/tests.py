from django.test import TestCase

# Create your tests here.
# tienda/tests.py

from django.test import TestCase, Client
from django.contrib.auth.models import User
from decimal import Decimal
from .models import Categoria, Marca, Producto, Talla, Carrito, ItemCarrito

class ProductoTestCase(TestCase):
    """Tests para el modelo Producto"""
    
    def setUp(self):
        """Configuración inicial para los tests"""
        self.categoria = Categoria.objects.create(
            nombre='Running',
            descripcion='Zapatos para correr'
        )
        
        self.marca = Marca.objects.create(
            nombre='Nike',
            descripcion='Marca deportiva'
        )
        
        self.producto = Producto.objects.create(
            nombre='Air Zoom Pegasus',
            descripcion='Zapatos de running',
            precio=Decimal('350000.00'),
            precio_oferta=Decimal('280000.00'),
            categoria=self.categoria,
            marca=self.marca,
            color='Negro',
            genero='U'
        )
    
    def test_producto_creacion(self):
        """Test: Crear un producto"""
        self.assertEqual(self.producto.nombre, 'Air Zoom Pegasus')
        self.assertEqual(self.producto.precio, Decimal('350000.00'))
    
    def test_precio_final(self):
        """Test: Precio final con oferta"""
        self.assertEqual(self.producto.precio_final, Decimal('280000.00'))
    
    def test_tiene_descuento(self):
        """Test: Verificar si tiene descuento"""
        self.assertTrue(self.producto.tiene_descuento)
    
    def test_porcentaje_descuento(self):
        """Test: Calcular porcentaje de descuento"""
        self.assertEqual(self.producto.porcentaje_descuento, 20)
    
    def test_slug_generado(self):
        """Test: Slug se genera automáticamente"""
        self.assertTrue(self.producto.slug)


class CarritoTestCase(TestCase):
    """Tests para el carrito de compras"""
    
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
        
        self.categoria = Categoria.objects.create(nombre='Running')
        self.marca = Marca.objects.create(nombre='Adidas')
        
        self.producto = Producto.objects.create(
            nombre='Ultraboost',
            descripcion='Zapatos de running',
            precio=Decimal('400000.00'),
            categoria=self.categoria,
            marca=self.marca,
            color='Blanco',
            genero='U'
        )
        
        self.talla = Talla.objects.create(
            producto=self.producto,
            talla='42',
            stock=10
        )
        
        self.carrito = Carrito.objects.create(usuario=self.user)
    
    def test_agregar_item_carrito(self):
        """Test: Agregar item al carrito"""
        item = ItemCarrito.objects.create(
            carrito=self.carrito,
            producto=self.producto,
            talla=self.talla,
            cantidad=2
        )
        
        self.assertEqual(self.carrito.total_items, 2)
        self.assertEqual(item.total, Decimal('800000.00'))
    
    def test_subtotal_carrito(self):
        """Test: Calcular subtotal del carrito"""
        ItemCarrito.objects.create(
            carrito=self.carrito,
            producto=self.producto,
            talla=self.talla,
            cantidad=3
        )
        
        self.assertEqual(self.carrito.subtotal, Decimal('1200000.00'))


class ViewsTestCase(TestCase):
    """Tests para las vistas"""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
    
    def test_index_view(self):
        """Test: Vista de página principal"""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'tienda/index.html')
    
    def test_productos_view(self):
        """Test: Vista de lista de productos"""
        response = self.client.get('/productos/')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'tienda/productos.html')
    
    def test_carrito_requiere_login(self):
        """Test: Carrito requiere autenticación"""
        response = self.client.get('/carrito/')
        self.assertEqual(response.status_code, 302)  # Redirect al login
    
    def test_carrito_con_login(self):
        """Test: Carrito con usuario autenticado"""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get('/carrito/')
        self.assertEqual(response.status_code, 200)


# Ejecutar tests con: python manage.py test tienda