from django import forms
from orders.models import Pedido, DetallePedido


class PedidoForm(forms.ModelForm):
    class Meta:
        model = Pedido
        fields = ['cliente', 'estado', 'tipo_entrega', 'fecha_entrega_estimada', 'observaciones']
        widgets = {
            'cliente': forms.Select(attrs={'class': 'form-select'}),
            'estado': forms.Select(attrs={'class': 'form-select'}),
            'tipo_entrega': forms.Select(attrs={'class': 'form-select'}),
            'fecha_entrega_estimada': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'observaciones': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class DetallePedidoForm(forms.ModelForm):
    class Meta:
        model = DetallePedido
        fields = ['producto', 'cantidad', 'precio_unitario']
        widgets = {
            'producto': forms.Select(attrs={'class': 'form-select'}),
            'cantidad': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'precio_unitario': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        }


class PedidoEstadoForm(forms.ModelForm):
    """Formulario simple para cambiar solo el estado del pedido"""
    class Meta:
        model = Pedido
        fields = ['estado', 'motivo_rechazo']
        widgets = {
            'estado': forms.Select(attrs={'class': 'form-select'}),
            'motivo_rechazo': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
