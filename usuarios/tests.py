from django.test import TestCase

# Create your tests here.
# usuarios/tests.py

from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from .models import Perfil

class PerfilTestCase(TestCase):
    """Tests para el modelo Perfil"""
    
    def setUp(self):
        """Configuración inicial"""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123',
            first_name='Test',
            last_name='User'
        )
    
    def test_perfil_creado_automaticamente(self):
        """Test: Perfil se crea automáticamente al crear usuario"""
        self.assertTrue(hasattr(self.user, 'perfil'))
        self.assertIsInstance(self.user.perfil, Perfil)
    
    def test_nombre_completo(self):
        """Test: Obtener nombre completo"""
        self.assertEqual(self.user.perfil.nombre_completo, 'Test User')
    
    def test_tiene_direccion(self):
        """Test: Verificar si tiene dirección completa"""
        perfil = self.user.perfil
        self.assertFalse(perfil.tiene_direccion)
        
        perfil.direccion = 'Calle 123'
        perfil.ciudad = 'Barranquilla'
        perfil.departamento = 'Atlántico'
        perfil.save()
        
        self.assertTrue(perfil.tiene_direccion)


class RegistroViewTestCase(TestCase):
    """Tests para el registro de usuarios"""
    
    def setUp(self):
        self.client = Client()
        self.registro_url = reverse('usuarios:registro')
    
    def test_registro_get(self):
        """Test: Acceder a página de registro"""
        response = self.client.get(self.registro_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'usuarios/registro.html')
    
    def test_registro_exitoso(self):
        """Test: Registro de usuario exitoso"""
        data = {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'first_name': 'New',
            'last_name': 'User',
            'password1': 'testpass123',
            'password2': 'testpass123',
        }
        
        response = self.client.post(self.registro_url, data)
        
        # Verificar que el usuario fue creado
        self.assertTrue(User.objects.filter(username='newuser').exists())
        
        # Verificar redirección
        self.assertEqual(response.status_code, 302)
    
    def test_registro_passwords_no_coinciden(self):
        """Test: Las contraseñas no coinciden"""
        data = {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'first_name': 'New',
            'last_name': 'User',
            'password1': 'testpass123',
            'password2': 'differentpass',
        }
        
        response = self.client.post(self.registro_url, data)
        
        # Verificar que el usuario NO fue creado
        self.assertFalse(User.objects.filter(username='newuser').exists())
        
        # Verificar que sigue en la misma página
        self.assertEqual(response.status_code, 200)


class LoginViewTestCase(TestCase):
    """Tests para inicio de sesión"""
    
    def setUp(self):
        self.client = Client()
        self.login_url = reverse('usuarios:login')
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123'
        )
    
    def test_login_get(self):
        """Test: Acceder a página de login"""
        response = self.client.get(self.login_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'usuarios/login.html')
    
    def test_login_exitoso(self):
        """Test: Login exitoso"""
        data = {
            'username': 'testuser',
            'password': 'testpass123',
        }
        
        response = self.client.post(self.login_url, data)
        
        # Verificar que el usuario está autenticado
        self.assertTrue(response.wsgi_request.user.is_authenticated)
        
        # Verificar redirección
        self.assertEqual(response.status_code, 302)
    
    def test_login_credenciales_incorrectas(self):
        """Test: Login con credenciales incorrectas"""
        data = {
            'username': 'testuser',
            'password': 'wrongpassword',
        }
        
        response = self.client.post(self.login_url, data)
        
        # Verificar que el usuario NO está autenticado
        self.assertFalse(response.wsgi_request.user.is_authenticated)


class PerfilViewTestCase(TestCase):
    """Tests para vistas de perfil"""
    
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123',
            email='test@example.com'
        )
        self.perfil_url = reverse('usuarios:perfil')
    
    def test_perfil_requiere_login(self):
        """Test: Perfil requiere autenticación"""
        response = self.client.get(self.perfil_url)
        self.assertEqual(response.status_code, 302)  # Redirect al login
    
    def test_perfil_con_login(self):
        """Test: Acceder al perfil con autenticación"""
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(self.perfil_url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'usuarios/perfil.html')


# Ejecutar tests con: python manage.py test usuarios