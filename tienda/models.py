from django.db import models

# Create your models here.
# tienda/models.py

from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils.text import slugify

class Categoria(models.Model):
    """Categorías de zapatos deportivos"""
    nombre = models.CharField(max_length=100, unique=True)
    descripcion = models.TextField(blank=True)
    slug = models.SlugField(max_length=100, unique=True, blank=True)
    activo = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Categoría'
        verbose_name_plural = 'Categorías'
        ordering = ['nombre']
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.nombre)
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.nombre


class Marca(models.Model):
    """Marcas de zapatos"""
    nombre = models.CharField(max_length=100, unique=True)
    descripcion = models.TextField(blank=True)
    logo = models.ImageField(upload_to='marcas/', blank=True, null=True)
    activo = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = 'Marca'
        verbose_name_plural = 'Marcas'
        ordering = ['nombre']
    
    def __str__(self):
        return self.nombre


class Producto(models.Model):
    """Zapatos deportivos"""
    GENERO_CHOICES = [
        ('H', 'Hombre'),
        ('M', 'Mujer'),
        ('U', 'Unisex'),
        ('N', 'Niño/Niña'),
    ]
    
    nombre = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    descripcion = models.TextField()
    precio = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    precio_oferta = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, validators=[MinValueValidator(0)])
    
    categoria = models.ForeignKey(Categoria, on_delete=models.CASCADE, related_name='productos')
    marca = models.ForeignKey(Marca, on_delete=models.CASCADE, related_name='productos')
    genero = models.CharField(max_length=1, choices=GENERO_CHOICES, default='U')
    
    # Características
    color = models.CharField(max_length=50)
    material = models.CharField(max_length=100, blank=True)
    peso = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True, help_text="Peso en gramos")
    
    # Imágenes
    imagen_principal = models.ImageField(upload_to='productos/', blank=True, null=True)
    imagen_2 = models.ImageField(upload_to='productos/', blank=True, null=True)
    imagen_3 = models.ImageField(upload_to='productos/', blank=True, null=True)
    imagen_4 = models.ImageField(upload_to='productos/', blank=True, null=True)
    
    # Control
    destacado = models.BooleanField(default=False, help_text="Mostrar en página principal")
    nuevo = models.BooleanField(default=True)
    activo = models.BooleanField(default=True)
    
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Producto'
        verbose_name_plural = 'Productos'
        ordering = ['-fecha_creacion']
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(f"{self.marca}-{self.nombre}")
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.marca} - {self.nombre}"
    
    @property
    def precio_final(self):
        """Retorna el precio con oferta si existe, sino el precio normal"""
        return self.precio_oferta if self.precio_oferta else self.precio
    
    @property
    def tiene_descuento(self):
        """Verifica si tiene descuento"""
        return self.precio_oferta is not None and self.precio_oferta < self.precio
    
    @property
    def porcentaje_descuento(self):
        """Calcula el porcentaje de descuento"""
        if self.tiene_descuento:
            descuento = ((self.precio - self.precio_oferta) / self.precio) * 100
            return int(descuento)
        return 0
    
    @property
    def stock_total(self):
        """Stock total sumando todas las tallas"""
        return sum(talla.stock for talla in self.tallas.all())


class Talla(models.Model):
    """Inventario por talla de cada producto"""
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, related_name='tallas')
    talla = models.CharField(max_length=10)  # 38, 39, 40, etc.
    stock = models.PositiveIntegerField(default=0)
    activo = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = 'Talla'
        verbose_name_plural = 'Tallas'
        unique_together = ['producto', 'talla']
        ordering = ['talla']
    
    def __str__(self):
        return f"{self.producto.nombre} - Talla {self.talla} (Stock: {self.stock})"
    
    @property
    def disponible(self):
        """Verifica si hay stock disponible"""
        return self.stock > 0 and self.activo


class Carrito(models.Model):
    """Carrito de compras"""
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='carritos')
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    activo = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = 'Carrito'
        verbose_name_plural = 'Carritos'
    
    def __str__(self):
        return f"Carrito de {self.usuario.username}"
    
    @property
    def total_items(self):
        """Total de productos en el carrito"""
        return sum(item.cantidad for item in self.items.all())
    
    @property
    def subtotal(self):
        """Subtotal del carrito"""
        return sum(item.total for item in self.items.all())


class ItemCarrito(models.Model):
    """Items dentro del carrito"""
    carrito = models.ForeignKey(Carrito, on_delete=models.CASCADE, related_name='items')
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE)
    talla = models.ForeignKey(Talla, on_delete=models.CASCADE)
    cantidad = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    fecha_agregado = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Item del Carrito'
        verbose_name_plural = 'Items del Carrito'
        unique_together = ['carrito', 'producto', 'talla']
    
    def __str__(self):
        return f"{self.cantidad}x {self.producto.nombre} - Talla {self.talla.talla}"
    
    @property
    def precio_unitario(self):
        """Precio unitario del producto"""
        return self.producto.precio_final
    
    @property
    def total(self):
        """Total del item (precio x cantidad)"""
        return self.precio_unitario * self.cantidad


class Pedido(models.Model):
    """Pedidos realizados"""
    ESTADO_CHOICES = [
        ('pendiente', 'Pendiente'),
        ('confirmado', 'Confirmado'),
        ('procesando', 'Procesando'),
        ('enviado', 'Enviado'),
        ('entregado', 'Entregado'),
        ('cancelado', 'Cancelado'),
    ]
    
    METODO_PAGO_CHOICES = [
        ('efectivo', 'Efectivo contra entrega'),
        ('tarjeta', 'Tarjeta de crédito/débito'),
        ('pse', 'PSE'),
        ('nequi', 'Nequi'),
        ('daviplata', 'Daviplata'),
        ('transferencia', 'Transferencia bancaria'),
    ]
    
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='pedidos')
    numero_pedido = models.CharField(max_length=20, unique=True, editable=False)
    
    # Información de envío
    nombre_completo = models.CharField(max_length=200)
    telefono = models.CharField(max_length=20)
    email = models.EmailField()
    direccion = models.CharField(max_length=300)
    ciudad = models.CharField(max_length=100)
    departamento = models.CharField(max_length=100)
    codigo_postal = models.CharField(max_length=10, blank=True)
    
    # Detalles del pedido
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    costo_envio = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    
    metodo_pago = models.CharField(max_length=20, choices=METODO_PAGO_CHOICES)
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='pendiente')
    
    notas = models.TextField(blank=True, help_text="Notas adicionales del cliente")
    
    fecha_pedido = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Pedido'
        verbose_name_plural = 'Pedidos'
        ordering = ['-fecha_pedido']
    
    def save(self, *args, **kwargs):
        if not self.numero_pedido:
            # Generar número de pedido único
            import random
            import string
            while True:
                numero = 'JS' + ''.join(random.choices(string.digits, k=8))
                if not Pedido.objects.filter(numero_pedido=numero).exists():
                    self.numero_pedido = numero
                    break
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"Pedido {self.numero_pedido} - {self.usuario.username}"
    
    @property
    def cantidad_items(self):
        """Cantidad total de items en el pedido"""
        return sum(item.cantidad for item in self.items.all())


class DetallePedido(models.Model):
    """Detalle de cada producto en el pedido"""
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name='items')
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE)
    talla = models.CharField(max_length=10)
    cantidad = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    
    class Meta:
        verbose_name = 'Detalle del Pedido'
        verbose_name_plural = 'Detalles de Pedidos'
    
    def __str__(self):
        return f"{self.cantidad}x {self.producto.nombre}"
    
    def save(self, *args, **kwargs):
        self.subtotal = self.precio_unitario * self.cantidad
        super().save(*args, **kwargs)


class Resena(models.Model):
    """Reseñas de productos"""
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, related_name='resenas')
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    calificacion = models.PositiveIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comentario = models.TextField()
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    verificado = models.BooleanField(default=False, help_text="¿El usuario compró este producto?")
    
    class Meta:
        verbose_name = 'Reseña'
        verbose_name_plural = 'Reseñas'
        unique_together = ['producto', 'usuario']
        ordering = ['-fecha_creacion']
    
    def __str__(self):
        return f"Reseña de {self.usuario.username} - {self.producto.nombre} ({self.calificacion}⭐)"