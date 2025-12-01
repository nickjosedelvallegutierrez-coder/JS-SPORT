# Archivo generado automáticamente
# tienda/forms.py

from django import forms
from .models import Resena, Pedido

class CheckoutForm(forms.Form):
    """Formulario de checkout"""
    nombre_completo = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Nombre completo'
        })
    )
    
    telefono = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Teléfono de contacto'
        })
    )
    
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'correo@ejemplo.com'
        })
    )
    
    direccion = forms.CharField(
        max_length=300,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Dirección de entrega'
        })
    )
    
    ciudad = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Ciudad'
        })
    )
    
    departamento = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Departamento'
        })
    )
    
    codigo_postal = forms.CharField(
        max_length=10,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Código postal (opcional)'
        })
    )
    
    metodo_pago = forms.ChoiceField(
        choices=Pedido.METODO_PAGO_CHOICES,
        widget=forms.RadioSelect(attrs={
            'class': 'form-check-input'
        })
    )
    
    notas = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'placeholder': 'Notas adicionales (opcional)',
            'rows': 3
        })
    )


class ResenaForm(forms.ModelForm):
    """Formulario para agregar reseñas"""
    class Meta:
        model = Resena
        fields = ['calificacion', 'comentario']
        widgets = {
            'calificacion': forms.RadioSelect(choices=[(i, f'{i} ⭐') for i in range(1, 6)]),
            'comentario': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Comparte tu experiencia con este producto...',
                'rows': 4
            })
        }
        labels = {
            'calificacion': 'Calificación',
            'comentario': 'Tu reseña'
        }