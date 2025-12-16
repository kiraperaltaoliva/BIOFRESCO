from django.db import models
from django.contrib.auth.models import User

class TipoCliente(models.Model):
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = "Tipos de Cliente"

    def __str__(self):
        return self.nombre


class Cliente(models.Model):
    TIPO_CHOICES = [
        ('HORECA', 'Horeca (Hoteles, Restaurantes, Casinos)'),
        ('RETAIL', 'Retail'),
        ('CADENA', 'Cadena de Comida Rápida'),
        ('HOSPITAL', 'Hospital/Salud'),
        ('PARTICULAR', 'Cliente Particular'),
        ('OTRO', 'Otro'),
    ]

    usuario = models.OneToOneField(User, on_delete=models.CASCADE, related_name='cliente', null=True, blank=True)
    nombre_empresa = models.CharField(max_length=200, blank=True, help_text="Opcional para clientes particulares")
    rut = models.CharField(max_length=12, unique=True)
    tipo_cliente = models.CharField(max_length=20, choices=TIPO_CHOICES, default='PARTICULAR')

    # Contacto
    nombre_contacto = models.CharField(max_length=200)
    telefono = models.CharField(max_length=20)
    email = models.EmailField()

    # Dirección (opcional para registro inicial)
    direccion = models.CharField(max_length=300, blank=True, default='')
    ciudad = models.CharField(max_length=100, blank=True, default='')
    region = models.CharField(max_length=100, blank=True, default='')

    # Configuración especial
    requerimientos_especiales = models.TextField(blank=True, help_text="Requisitos especiales de empaque, etiquetas, etc.")
    formato_caja = models.CharField(max_length=100, blank=True)
    formato_etiqueta = models.CharField(max_length=100, blank=True)

    # Configuración comercial
    activo = models.BooleanField(default=True)
    permite_entregas_flash = models.BooleanField(default=False, help_text="Cliente con prioridad para entregas urgentes")
    frecuencia_pedidos = models.CharField(max_length=100, blank=True, help_text="Ej: Diario, 3 veces por semana")

    # Auditoría
    fecha_registro = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['nombre_contacto']

    def __str__(self):
        if self.nombre_empresa:
            return f"{self.nombre_empresa} ({self.get_tipo_cliente_display()})"
        return f"{self.nombre_contacto} ({self.get_tipo_cliente_display()})"

    @property
    def nombre_display(self):
        """Retorna el nombre a mostrar: empresa si existe, sino nombre de contacto"""
        return self.nombre_empresa if self.nombre_empresa else self.nombre_contacto


class CarritoItem(models.Model):
    """Modelo para el carrito de compras temporal"""
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='carrito_items')
    producto = models.ForeignKey('inventory.Producto', on_delete=models.CASCADE)
    cantidad = models.DecimalField(max_digits=10, decimal_places=2)
    fecha_agregado = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Items del Carrito"
        unique_together = ['usuario', 'producto']

    def __str__(self):
        return f"{self.usuario.username} - {self.producto.nombre}: {self.cantidad}"

    @property
    def subtotal(self):
        return self.cantidad * self.producto.precio
