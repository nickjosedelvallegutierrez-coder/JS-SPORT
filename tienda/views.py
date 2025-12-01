from django.shortcuts import render

# Create your views here.
# tienda/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Avg, Count
from .models import (
    Producto, Categoria, Marca, Carrito, 
    ItemCarrito, Pedido, DetallePedido, Resena, Talla
)
from .forms import CheckoutForm, ResenaForm
from decimal import Decimal

# ===================== PÁGINA PRINCIPAL =====================
def index(request):
    """Página principal de la tienda"""
    productos_destacados = Producto.objects.filter(activo=True, destacado=True)[:8]
    productos_nuevos = Producto.objects.filter(activo=True, nuevo=True)[:8]
    categorias = Categoria.objects.filter(activo=True)
    
    context = {
        'productos_destacados': productos_destacados,
        'productos_nuevos': productos_nuevos,
        'categorias': categorias,
    }
    return render(request, 'tienda/index.html', context)


# ===================== PRODUCTOS =====================
def lista_productos(request):
    """Lista todos los productos con filtros"""
    productos = Producto.objects.filter(activo=True)
    
    # Filtros
    categoria_slug = request.GET.get('categoria')
    marca_id = request.GET.get('marca')
    genero = request.GET.get('genero')
    orden = request.GET.get('orden', 'reciente')
    
    if categoria_slug:
        productos = productos.filter(categoria__slug=categoria_slug)
    
    if marca_id:
        productos = productos.filter(marca_id=marca_id)
    
    if genero:
        productos = productos.filter(genero=genero)
    
    # Ordenamiento
    if orden == 'precio_menor':
        productos = productos.order_by('precio')
    elif orden == 'precio_mayor':
        productos = productos.order_by('-precio')
    elif orden == 'nombre':
        productos = productos.order_by('nombre')
    else:  # reciente
        productos = productos.order_by('-fecha_creacion')
    
    categorias = Categoria.objects.filter(activo=True)
    marcas = Marca.objects.filter(activo=True)
    
    context = {
        'productos': productos,
        'categorias': categorias,
        'marcas': marcas,
        'categoria_actual': categoria_slug,
        'marca_actual': marca_id,
        'genero_actual': genero,
        'orden_actual': orden,
    }
    return render(request, 'tienda/productos.html', context)


def detalle_producto(request, slug):
    """Detalle de un producto específico"""
    producto = get_object_or_404(Producto, slug=slug, activo=True)
    productos_relacionados = Producto.objects.filter(
        categoria=producto.categoria,
        activo=True
    ).exclude(id=producto.id)[:4]
    
    # Reseñas
    resenas = producto.resenas.all()
    promedio_calificacion = resenas.aggregate(Avg('calificacion'))['calificacion__avg']
    
    context = {
        'producto': producto,
        'productos_relacionados': productos_relacionados,
        'resenas': resenas,
        'promedio_calificacion': promedio_calificacion,
    }
    return render(request, 'tienda/detalle_producto.html', context)


def productos_por_categoria(request, slug):
    """Productos filtrados por categoría"""
    categoria = get_object_or_404(Categoria, slug=slug, activo=True)
    productos = Producto.objects.filter(categoria=categoria, activo=True)
    
    context = {
        'categoria': categoria,
        'productos': productos,
    }
    return render(request, 'tienda/categoria.html', context)


def productos_por_marca(request, marca_id):
    """Productos filtrados por marca"""
    marca = get_object_or_404(Marca, id=marca_id, activo=True)
    productos = Producto.objects.filter(marca=marca, activo=True)
    
    context = {
        'marca': marca,
        'productos': productos,
    }
    return render(request, 'tienda/marca.html', context)


def buscar_productos(request):
    """Búsqueda de productos"""
    query = request.GET.get('q', '')
    productos = Producto.objects.none()
    
    if query:
        productos = Producto.objects.filter(
            Q(nombre__icontains=query) |
            Q(descripcion__icontains=query) |
            Q(marca__nombre__icontains=query) |
            Q(categoria__nombre__icontains=query),
            activo=True
        ).distinct()
    
    context = {
        'productos': productos,
        'query': query,
    }
    return render(request, 'tienda/buscar.html', context)


# ===================== CARRITO =====================
def obtener_carrito(request):
    """Obtiene o crea el carrito del usuario"""
    if request.user.is_authenticated:
        carrito, created = Carrito.objects.get_or_create(
            usuario=request.user,
            activo=True
        )
        return carrito
    return None


@login_required
def ver_carrito(request):
    """Ver carrito de compras"""
    carrito = obtener_carrito(request)
    
    context = {
        'carrito': carrito,
    }
    return render(request, 'tienda/carrito.html', context)


@login_required
def agregar_al_carrito(request, producto_id):
    """Agregar producto al carrito"""
    if request.method == 'POST':
        producto = get_object_or_404(Producto, id=producto_id, activo=True)
        talla_id = request.POST.get('talla')
        cantidad = int(request.POST.get('cantidad', 1))
        
        if not talla_id:
            messages.error(request, 'Por favor selecciona una talla')
            return redirect('tienda:detalle_producto', slug=producto.slug)
        
        talla = get_object_or_404(Talla, id=talla_id, producto=producto)
        
        if talla.stock < cantidad:
            messages.error(request, f'Stock insuficiente. Solo hay {talla.stock} unidades disponibles')
            return redirect('tienda:detalle_producto', slug=producto.slug)
        
        carrito = obtener_carrito(request)
        
        # Verificar si ya existe el item
        item, created = ItemCarrito.objects.get_or_create(
            carrito=carrito,
            producto=producto,
            talla=talla,
            defaults={'cantidad': cantidad}
        )
        
        if not created:
            item.cantidad += cantidad
            if item.cantidad > talla.stock:
                messages.error(request, f'No puedes agregar más de {talla.stock} unidades')
                return redirect('tienda:detalle_producto', slug=producto.slug)
            item.save()
        
        messages.success(request, f'{producto.nombre} agregado al carrito')
        return redirect('tienda:ver_carrito')
    
    return redirect('tienda:index')


@login_required
def actualizar_carrito(request, item_id):
    """Actualizar cantidad de un item en el carrito"""
    if request.method == 'POST':
        item = get_object_or_404(ItemCarrito, id=item_id, carrito__usuario=request.user)
        cantidad = int(request.POST.get('cantidad', 1))
        
        if cantidad > item.talla.stock:
            messages.error(request, 'Stock insuficiente')
        elif cantidad > 0:
            item.cantidad = cantidad
            item.save()
            messages.success(request, 'Carrito actualizado')
        else:
            item.delete()
            messages.success(request, 'Producto eliminado del carrito')
    
    return redirect('tienda:ver_carrito')


@login_required
def eliminar_del_carrito(request, item_id):
    """Eliminar item del carrito"""
    item = get_object_or_404(ItemCarrito, id=item_id, carrito__usuario=request.user)
    item.delete()
    messages.success(request, 'Producto eliminado del carrito')
    return redirect('tienda:ver_carrito')


# ===================== CHECKOUT =====================
@login_required
def checkout(request):
    """Proceso de finalización de compra"""
    carrito = obtener_carrito(request)
    
    if not carrito or carrito.total_items == 0:
        messages.warning(request, 'Tu carrito está vacío')
        return redirect('tienda:ver_carrito')
    
    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            # Crear pedido
            pedido = Pedido.objects.create(
                usuario=request.user,
                nombre_completo=form.cleaned_data['nombre_completo'],
                telefono=form.cleaned_data['telefono'],
                email=form.cleaned_data['email'],
                direccion=form.cleaned_data['direccion'],
                ciudad=form.cleaned_data['ciudad'],
                departamento=form.cleaned_data['departamento'],
                codigo_postal=form.cleaned_data.get('codigo_postal', ''),
                subtotal=carrito.subtotal,
                costo_envio=Decimal('15000.00'),
                total=carrito.subtotal + Decimal('15000.00'),
                metodo_pago=form.cleaned_data['metodo_pago'],
                notas=form.cleaned_data.get('notas', '')
            )
            
            # Crear detalles del pedido
            for item in carrito.items.all():
                DetallePedido.objects.create(
                    pedido=pedido,
                    producto=item.producto,
                    talla=item.talla.talla,
                    cantidad=item.cantidad,
                    precio_unitario=item.precio_unitario,
                    subtotal=item.total
                )
                
                # Reducir stock
                item.talla.stock -= item.cantidad
                item.talla.save()
            
            # Vaciar carrito
            carrito.items.all().delete()
            carrito.activo = False
            carrito.save()
            
            messages.success(request, f'¡Pedido realizado exitosamente! Número: {pedido.numero_pedido}')
            return redirect('tienda:confirmacion_pedido', numero_pedido=pedido.numero_pedido)
        else:
            # Mostrar errores del formulario
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        # Pre-llenar con datos del perfil
        initial_data = {
            'nombre_completo': request.user.get_full_name(),
            'email': request.user.email,
        }
        if hasattr(request.user, 'perfil'):
            perfil = request.user.perfil
            initial_data.update({
                'telefono': perfil.telefono,
                'direccion': perfil.direccion,
                'ciudad': perfil.ciudad,
                'departamento': perfil.departamento,
                'codigo_postal': perfil.codigo_postal,
            })
        form = CheckoutForm(initial=initial_data)
    
    context = {
        'carrito': carrito,
        'form': form,
        'costo_envio': Decimal('15000.00'),
    }
    return render(request, 'tienda/checkout.html', context)


@login_required
def confirmacion_pedido(request, numero_pedido):
    """Página de confirmación del pedido"""
    pedido = get_object_or_404(Pedido, numero_pedido=numero_pedido, usuario=request.user)
    
    context = {
        'pedido': pedido,
    }
    return render(request, 'tienda/confirmacion_pedido.html', context)


# ===================== PEDIDOS =====================
@login_required
def mis_pedidos(request):
    """Lista de pedidos del usuario"""
    pedidos = Pedido.objects.filter(usuario=request.user).order_by('-fecha_pedido')
    
    context = {
        'pedidos': pedidos,
    }
    return render(request, 'tienda/mis_pedidos.html', context)


@login_required
def detalle_pedido(request, numero_pedido):
    """Detalle de un pedido específico"""
    pedido = get_object_or_404(Pedido, numero_pedido=numero_pedido, usuario=request.user)
    
    context = {
        'pedido': pedido,
    }
    return render(request, 'tienda/detalle_pedido.html', context)


# ===================== RESEÑAS =====================
@login_required
def agregar_resena(request, producto_id):
    """Agregar reseña a un producto"""
    producto = get_object_or_404(Producto, id=producto_id)
    
    # Verificar si ya tiene reseña
    if Resena.objects.filter(producto=producto, usuario=request.user).exists():
        messages.warning(request, 'Ya has dejado una reseña para este producto')
        return redirect('tienda:detalle_producto', slug=producto.slug)
    
    if request.method == 'POST':
        form = ResenaForm(request.POST)
        if form.is_valid():
            resena = form.save(commit=False)
            resena.producto = producto
            resena.usuario = request.user
            resena.save()
            messages.success(request, '¡Gracias por tu reseña!')
            return redirect('tienda:detalle_producto', slug=producto.slug)
    else:
        form = ResenaForm()
    
    context = {
        'form': form,
        'producto': producto,
    }
    return render(request, 'tienda/agregar_resena.html', context)

# ===================== PÁGINAS INFORMATIVAS =====================
def sobre_nosotros(request):
    """Página Sobre Nosotros"""
    return render(request, 'tienda/sobre_nosotros.html')


def contacto(request):
    """Página de contacto"""
    if request.method == 'POST':
        nombre = request.POST.get('nombre')
        email = request.POST.get('email')
        asunto = request.POST.get('asunto')
        mensaje = request.POST.get('mensaje')
        
        # Aquí puedes agregar lógica para enviar email
        messages.success(request, '¡Mensaje enviado! Te contactaremos pronto.')
        return redirect('tienda:contacto')
    
    return render(request, 'tienda/contacto.html')


def preguntas_frecuentes(request):
    """Página de preguntas frecuentes"""
    return render(request, 'tienda/preguntas_frecuentes.html')


def envios_devoluciones(request):
    """Página de envíos y devoluciones"""
    return render(request, 'tienda/envios_devoluciones.html')


def terminos_condiciones(request):
    """Página de términos y condiciones"""
    return render(request, 'tienda/terminos_condiciones.html')


def politica_privacidad(request):
    """Página de política de privacidad"""
    return render(request, 'tienda/politica_privacidad.html')