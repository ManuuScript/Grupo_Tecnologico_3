
from django import forms
from .models import Producto


class ProductoForm(forms.ModelForm):

    class Meta:
        model = Producto

        fields = [
            'descripcion',
            'precio',
            'stock',
            'codigo_barras',
            'id_usuario',
        ]

        labels = {
            'descripcion': 'Descripción del producto',
            'precio': 'Precio (RD$)',
            'stock': 'Cantidad disponible',
            'codigo_barras': 'Código de barras',
            'id_usuario': 'Usuario responsable',
        }

        widgets = {
            'descripcion': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombre del producto'
            }),
            'precio': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0'
            }),
            'stock': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0'
            }),
            'codigo_barras': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Código de barras'
            }),
            'id_usuario': forms.Select(attrs={
                'class': 'form-select'
            }),
        }

    def clean_precio(self):
        precio = self.cleaned_data['precio']
        if precio < 0:
            raise forms.ValidationError(
                'El precio no puede ser negativo.'
            )
        return precio

    def clean_stock(self):
        stock = self.cleaned_data['stock']
        if stock < 0:
            raise forms.ValidationError(
                'El stock no puede ser negativo.'
            )
        return stock
