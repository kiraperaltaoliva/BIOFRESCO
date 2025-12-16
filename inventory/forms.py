from django import forms
from inventory.models import Producto, Categoria, Proveedor, Merma, MovimientoStock, LoteDiario


class ProductoForm(forms.ModelForm):
    class Meta:
        model = Producto
        fields = [
            'nombre', 'tipo_producto', 'categoria', 'proveedor', 'descripcion', 'imagen_url', 'imagen',
            'stock_actual', 'stock_minimo', 'precio', 'unidad',
            'fecha_vencimiento', 'temporada', 'es_cuarta_gama', 'es_granel', 'activo'
        ]
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'tipo_producto': forms.Select(attrs={'class': 'form-select'}),
            'categoria': forms.Select(attrs={'class': 'form-select'}),
            'proveedor': forms.Select(attrs={'class': 'form-select'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'imagen_url': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://ejemplo.com/imagen.jpg'}),
            'imagen': forms.FileInput(attrs={'class': 'form-control'}),
            'stock_actual': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'stock_minimo': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'precio': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'unidad': forms.Select(attrs={'class': 'form-select'}),
            'fecha_vencimiento': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'temporada': forms.Select(attrs={'class': 'form-select'}),
            'es_cuarta_gama': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'es_granel': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'activo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class CategoriaForm(forms.ModelForm):
    class Meta:
        model = Categoria
        fields = ['nombre', 'descripcion']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class ProveedorForm(forms.ModelForm):
    class Meta:
        model = Proveedor
        fields = ['nombre', 'contacto', 'telefono', 'email', 'activo']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'contacto': forms.TextInput(attrs={'class': 'form-control'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'activo': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class MermaForm(forms.ModelForm):
    class Meta:
        model = Merma
        fields = ['producto', 'cantidad', 'motivo', 'descripcion']
        widgets = {
            'producto': forms.Select(attrs={'class': 'form-select'}),
            'cantidad': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'motivo': forms.Select(attrs={'class': 'form-select'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class MovimientoStockForm(forms.ModelForm):
    class Meta:
        model = MovimientoStock
        fields = ['producto', 'tipo', 'cantidad', 'proveedor', 'observaciones']
        widgets = {
            'producto': forms.Select(attrs={'class': 'form-select'}),
            'tipo': forms.Select(attrs={'class': 'form-select'}),
            'cantidad': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'proveedor': forms.Select(attrs={'class': 'form-select'}),
            'observaciones': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
        labels = {
            'producto': 'Producto',
            'tipo': 'Tipo de Movimiento',
            'cantidad': 'Cantidad',
            'proveedor': 'Proveedor (para entradas)',
            'observaciones': 'Observaciones',
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        # Solo mostrar productos inventariables en movimientos de stock
        self.fields['producto'].queryset = Producto.objects.filter(
            tipo_producto='INVENTARIABLE',
            activo=True
        )
        # Solo proveedores activos
        self.fields['proveedor'].queryset = Proveedor.objects.filter(activo=True)
        self.fields['proveedor'].required = False

    def save(self, commit=True):
        instance = super().save(commit=False)

        # Obtener el producto y su stock actual
        producto = instance.producto
        stock_anterior = producto.stock_actual

        # Calcular el nuevo stock segun el tipo de movimiento
        if instance.tipo == 'ENTRADA':
            stock_nuevo = stock_anterior + instance.cantidad
        elif instance.tipo in ['SALIDA', 'MERMA']:
            stock_nuevo = stock_anterior - instance.cantidad
        else:  # AJUSTE
            stock_nuevo = instance.cantidad  # El ajuste es el valor absoluto

        # Guardar los valores de stock
        instance.stock_anterior = stock_anterior
        instance.stock_nuevo = stock_nuevo
        instance.usuario = self.user

        if commit:
            instance.save()
            # Actualizar el stock del producto
            producto.stock_actual = stock_nuevo
            producto.save()

        return instance


class LoteDiarioForm(forms.ModelForm):
    """Formulario para registrar lotes diarios de productos flash"""
    class Meta:
        model = LoteDiario
        fields = ['producto', 'fecha', 'cantidad_adquirida', 'costo_adquisicion', 'observaciones']
        widgets = {
            'producto': forms.Select(attrs={'class': 'form-select'}),
            'fecha': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'cantidad_adquirida': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0.01'}),
            'costo_adquisicion': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'observaciones': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
        labels = {
            'producto': 'Producto Flash',
            'fecha': 'Fecha del Lote',
            'cantidad_adquirida': 'Cantidad Adquirida',
            'costo_adquisicion': 'Costo de Adquisicion (opcional)',
            'observaciones': 'Observaciones',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Solo mostrar productos no inventariables (flash)
        self.fields['producto'].queryset = Producto.objects.filter(
            tipo_producto='NO_INVENTARIABLE',
            activo=True
        )
