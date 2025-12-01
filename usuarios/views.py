from django.shortcuts import render

# Create your views here.
# usuarios/views.py

from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from .forms import RegistroForm, LoginForm, EditarPerfilForm, CambiarPasswordForm

def login_view(request):
    """Vista de inicio de sesión"""
    if request.user.is_authenticated:
        return redirect('tienda:index')
    
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                login(request, user)
                messages.success(request, f'¡Bienvenido de nuevo, {user.username}! 🎉')
                
                # Redirigir a la página anterior o al index
                next_url = request.GET.get('next', 'tienda:index')
                return redirect(next_url)
            else:
                messages.error(request, 'Usuario o contraseña incorrectos')
    else:
        form = LoginForm()
    
    context = {
        'form': form,
    }
    return render(request, 'usuarios/login.html', context)


def registro_view(request):
    """Vista de registro de usuarios"""
    if request.user.is_authenticated:
        return redirect('tienda:index')
    
    if request.method == 'POST':
        form = RegistroForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password1'])
            user.save()
            
            # Iniciar sesión automáticamente
            login(request, user)
            messages.success(request, '¡Cuenta creada exitosamente! Bienvenido a JS SPORT 🏃‍♂️')
            return redirect('tienda:index')
    else:
        form = RegistroForm()
    
    context = {
        'form': form,
    }
    return render(request, 'usuarios/registro.html', context)


@login_required
def perfil_view(request):
    """Vista del perfil del usuario"""
    perfil = request.user.perfil
    pedidos_recientes = request.user.pedidos.all()[:5]
    
    context = {
        'perfil': perfil,
        'pedidos_recientes': pedidos_recientes,
    }
    return render(request, 'usuarios/perfil.html', context)


@login_required
def editar_perfil(request):
    """Editar información del perfil"""
    perfil = request.user.perfil
    
    if request.method == 'POST':
        form = EditarPerfilForm(request.POST, request.FILES, instance=perfil)
        if form.is_valid():
            # Actualizar usuario
            user = request.user
            user.first_name = form.cleaned_data['first_name']
            user.last_name = form.cleaned_data['last_name']
            user.email = form.cleaned_data['email']
            user.save()
            
            # Actualizar perfil
            form.save()
            
            messages.success(request, 'Perfil actualizado correctamente ✅')
            return redirect('usuarios:perfil')
    else:
        initial_data = {
            'first_name': request.user.first_name,
            'last_name': request.user.last_name,
            'email': request.user.email,
        }
        form = EditarPerfilForm(instance=perfil, initial=initial_data)
    
    context = {
        'form': form,
    }
    return render(request, 'usuarios/editar_perfil.html', context)


@login_required
def cambiar_password(request):
    """Cambiar contraseña del usuario"""
    if request.method == 'POST':
        form = CambiarPasswordForm(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)  # Mantener la sesión activa
            messages.success(request, 'Contraseña actualizada correctamente 🔒')
            return redirect('usuarios:perfil')
    else:
        form = CambiarPasswordForm(request.user)
    
    context = {
        'form': form,
    }
    return render(request, 'usuarios/cambiar_password.html', context)