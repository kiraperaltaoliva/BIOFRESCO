from django.db import models
from django.utils import timezone
from datetime import timedelta

class Proveedor(models.Model):
    nombre = models.CharField(max_length=200)
    contacto = models.CharField(max_length=100, blank=True)
    telefono = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    activo = models.BooleanField(default=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Proveedores"

    def __str__(self):
        return self.nombre


class Categoria(models.Model):
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = "Categorías"

    def __str__(self):
        return self.nombre


class Producto(models.Model):
    UNIDAD_CHOICES = [
        ('KG', 'Kilogramo'),
        ('UN', 'Unidad'),
        ('CAJA', 'Caja'),
        ('PACK', 'Pack'),
        ('GR', 'Gramo'),
    ]

    TEMPORADA_CHOICES = [
        ('VERANO', 'Verano'),
        ('OTONO', 'Otoño'),
        ('INVIERNO', 'Invierno'),
        ('PRIMAVERA', 'Primavera'),
        ('TODO_ANO', 'Todo el año'),
    ]

    TIPO_PRODUCTO_CHOICES = [
        ('INVENTARIABLE', 'Inventariable'),
        ('NO_INVENTARIABLE', 'No Inventariable (Flash/Perecedero)'),
    ]

    nombre = models.CharField(max_length=200)
    tipo_producto = models.CharField(
        max_length=20,
        choices=TIPO_PRODUCTO_CHOICES,
        default='INVENTARIABLE',
        verbose_name='Tipo de Producto',
        help_text='Los productos no inventariables (flash) no usan stock tradicional'
    )
    categoria = models.ForeignKey(Categoria, on_delete=models.SET_NULL, null=True, related_name='productos')
    proveedor = models.ForeignKey(Proveedor, on_delete=models.SET_NULL, null=True, related_name='productos')
    descripcion = models.TextField(blank=True)
    imagen = models.ImageField(upload_to='productos/', blank=True, null=True)
    imagen_url = models.URLField(max_length=500, blank=True, null=True, help_text="URL de la imagen del producto")

    # Stock y precio
    stock_actual = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    stock_minimo = models.DecimalField(max_digits=10, decimal_places=2, default=10)
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    unidad = models.CharField(max_length=10, choices=UNIDAD_CHOICES, default='KG')

    # Fechas
    fecha_ingreso = models.DateTimeField(default=timezone.now)
    fecha_vencimiento = models.DateField(null=True, blank=True)

    # Características
    temporada = models.CharField(max_length=20, choices=TEMPORADA_CHOICES, default='TODO_ANO')
    es_cuarta_gama = models.BooleanField(default=False, help_text="Producto procesado y listo para consumir")
    es_granel = models.BooleanField(default=False)
    activo = models.BooleanField(default=True)

    # Auditoría
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['nombre']

    def __str__(self):
        return f"{self.nombre} ({self.get_unidad_display()})"

    @property
    def stock_bajo(self):
        """Retorna True si el stock está por debajo del mínimo"""
        return self.stock_actual <= self.stock_minimo

    @property
    def dias_para_vencer(self):
        """Retorna los días que faltan para vencer"""
        if self.fecha_vencimiento:
            delta = self.fecha_vencimiento - timezone.now().date()
            return delta.days
        return None

    @property
    def proximo_a_vencer(self):
        """Retorna True si el producto vence en 5 días o menos"""
        dias = self.dias_para_vencer
        return dias is not None and 0 <= dias <= 5

    @property
    def vencido(self):
        """Retorna True si el producto ya venció"""
        dias = self.dias_para_vencer
        return dias is not None and dias < 0

    def get_imagen_url(self):
        """Retorna la URL de la imagen, priorizando imagen_url sobre imagen subida"""
        if self.imagen_url:
            return self.imagen_url
        elif self.imagen:
            return self.imagen.url
        return None

    @property
    def es_no_inventariable(self):
        """Retorna True si es un producto flash/no inventariable"""
        return self.tipo_producto == 'NO_INVENTARIABLE'

    @property
    def es_flash(self):
        """Alias para es_no_inventariable"""
        return self.es_no_inventariable

    @property
    def disponible_hoy(self):
        """Para productos no inventariables: verifica si hay lote activo hoy"""
        if not self.es_no_inventariable:
            return self.stock_actual > 0
        hoy = timezone.now().date()
        return self.lotes_diarios.filter(
            fecha=hoy,
            activo=True
        ).exists()

    def get_lote_hoy(self):
        """Obtiene el lote activo del día para productos flash"""
        if not self.es_no_inventariable:
            return None
        hoy = timezone.now().date()
        return self.lotes_diarios.filter(fecha=hoy, activo=True).first()

    @property
    def cantidad_disponible_hoy(self):
        """Para productos flash: cantidad disponible del lote de hoy"""
        lote = self.get_lote_hoy()
        if lote:
            return lote.cantidad_disponible
        return 0


class HistorialPrecio(models.Model):
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, related_name='historial_precios')
    precio_anterior = models.DecimalField(max_digits=10, decimal_places=2)
    precio_nuevo = models.DecimalField(max_digits=10, decimal_places=2)
    fecha_cambio = models.DateTimeField(auto_now_add=True)
    usuario = models.ForeignKey('auth.User', on_delete=models.SET_NULL, null=True)
    motivo = models.CharField(max_length=200, blank=True)

    class Meta:
        verbose_name_plural = "Historial de Precios"
        ordering = ['-fecha_cambio']

    def __str__(self):
        return f"{self.producto.nombre}: ${self.precio_anterior} -> ${self.precio_nuevo}"


class MovimientoStock(models.Model):
    TIPO_CHOICES = [
        ('ENTRADA', 'Entrada'),
        ('SALIDA', 'Salida'),
        ('MERMA', 'Merma'),
        ('AJUSTE', 'Ajuste'),
    ]

    ESTADO_VERIFICACION_CHOICES = [
        ('PENDIENTE', 'Pendiente de Verificacion'),
        ('VERIFICADO', 'Verificado'),
        ('RECHAZADO', 'Rechazado'),
    ]

    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, related_name='movimientos')
    tipo = models.CharField(max_length=10, choices=TIPO_CHOICES)
    cantidad = models.DecimalField(max_digits=10, decimal_places=2)
    stock_anterior = models.DecimalField(max_digits=10, decimal_places=2)
    stock_nuevo = models.DecimalField(max_digits=10, decimal_places=2)
    fecha = models.DateTimeField(auto_now_add=True)
    usuario = models.ForeignKey('auth.User', on_delete=models.SET_NULL, null=True)
    observaciones = models.TextField(blank=True)
    # Referencia al pedido si es una salida
    pedido = models.ForeignKey('orders.Pedido', on_delete=models.SET_NULL, null=True, blank=True)
    # Proveedor para entradas de stock
    proveedor = models.ForeignKey(
        Proveedor,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='movimientos',
        verbose_name='Proveedor'
    )

    # Verificacion por bodeguero
    estado_verificacion = models.CharField(
        max_length=15,
        choices=ESTADO_VERIFICACION_CHOICES,
        default='PENDIENTE',
        verbose_name='Estado de Verificacion'
    )
    verificado_por = models.ForeignKey(
        'auth.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='movimientos_verificados'
    )
    fecha_verificacion = models.DateTimeField(null=True, blank=True)
    cantidad_real = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text='Cantidad real verificada por bodeguero'
    )
    diferencia_verificacion = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text='Diferencia entre cantidad ingresada y cantidad real'
    )
    notas_verificacion = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = "Movimientos de Stock"
        ordering = ['-fecha']

    def __str__(self):
        return f"{self.tipo} - {self.producto.nombre}: {self.cantidad} {self.producto.unidad}"


class Merma(models.Model):
    MOTIVO_CHOICES = [
        ('VENCIMIENTO', 'Vencimiento'),
        ('DAÑO', 'Daño/Deterioro'),
        ('RECHAZO_CLIENTE', 'Rechazo del cliente'),
        ('MAL_ALMACENAMIENTO', 'Mal almacenamiento'),
        ('TRANSPORTE', 'Daño en transporte'),
        ('OTRO', 'Otro'),
    ]

    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, related_name='mermas')
    cantidad = models.DecimalField(max_digits=10, decimal_places=2)
    motivo = models.CharField(max_length=30, choices=MOTIVO_CHOICES)
    descripcion = models.TextField(blank=True)
    fecha = models.DateTimeField(auto_now_add=True)
    usuario = models.ForeignKey('auth.User', on_delete=models.SET_NULL, null=True)
    costo_perdida = models.DecimalField(max_digits=10, decimal_places=2, editable=False)

    class Meta:
        verbose_name_plural = "Mermas"
        ordering = ['-fecha']

    def save(self, *args, **kwargs):
        # Calcular el costo de la pérdida
        self.costo_perdida = self.cantidad * self.producto.precio
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Merma: {self.producto.nombre} - {self.cantidad} {self.producto.unidad}"


class Alerta(models.Model):
    TIPO_CHOICES = [
        ('STOCK_BAJO', 'Stock Bajo'),
        ('PROXIMO_VENCER', 'Próximo a Vencer'),
        ('VENCIDO', 'Vencido'),
        ('MERMA_ALTA', 'Merma Alta'),
        ('PRODUCTO_FLASH', 'Producto Flash - Vender Hoy'),
        ('LOTE_SIN_VENDER', 'Lote Flash Sin Vender'),
    ]

    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES)
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, related_name='alertas')
    mensaje = models.CharField(max_length=300)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    vista = models.BooleanField(default=False)
    fecha_vista = models.DateTimeField(null=True, blank=True)
    activa = models.BooleanField(default=True)

    class Meta:
        verbose_name_plural = "Alertas"
        ordering = ['-fecha_creacion']

    def __str__(self):
        return f"{self.get_tipo_display()}: {self.producto.nombre}"

    def marcar_vista(self):
        self.vista = True
        self.fecha_vista = timezone.now()
        self.save()


class LoteDiario(models.Model):
    """
    Lote diario para productos no inventariables (flash/perecederos).
    Registra la cantidad adquirida cada día y controla disponibilidad.
    """
    producto = models.ForeignKey(
        Producto,
        on_delete=models.CASCADE,
        related_name='lotes_diarios',
        limit_choices_to={'tipo_producto': 'NO_INVENTARIABLE'}
    )
    fecha = models.DateField(default=timezone.now, verbose_name='Fecha del Lote')

    # Cantidades
    cantidad_adquirida = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name='Cantidad Adquirida',
        help_text='Cantidad que llegó/se adquirió'
    )
    cantidad_vendida = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name='Cantidad Vendida',
        help_text='Cantidad vendida durante el día'
    )
    cantidad_merma = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name='Cantidad Merma',
        help_text='Cantidad perdida/no vendida'
    )

    # Control
    activo = models.BooleanField(
        default=True,
        verbose_name='Activo',
        help_text='Si está activo, el producto aparece disponible'
    )

    # Costos para estadísticas
    costo_adquisicion = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name='Costo de Adquisición',
        help_text='Costo total de adquisición del lote'
    )

    # Auditoría
    usuario = models.ForeignKey('auth.User', on_delete=models.SET_NULL, null=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_cierre = models.DateTimeField(null=True, blank=True, verbose_name='Fecha de Cierre')
    observaciones = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Lote Diario'
        verbose_name_plural = 'Lotes Diarios'
        ordering = ['-fecha', '-fecha_creacion']
        unique_together = ['producto', 'fecha']

    def __str__(self):
        estado = 'Activo' if self.activo else 'Cerrado'
        return f"{self.producto.nombre} - {self.fecha} ({estado})"

    @property
    def cantidad_disponible(self):
        """Cantidad aún disponible para venta"""
        return self.cantidad_adquirida - self.cantidad_vendida - self.cantidad_merma

    @property
    def porcentaje_vendido(self):
        """Porcentaje del lote vendido"""
        if self.cantidad_adquirida > 0:
            return (self.cantidad_vendida / self.cantidad_adquirida) * 100
        return 0

    @property
    def valor_vendido(self):
        """Valor total de lo vendido"""
        return self.cantidad_vendida * self.producto.precio

    @property
    def valor_merma(self):
        """Valor de la merma"""
        return self.cantidad_merma * self.producto.precio

    def registrar_venta(self, cantidad):
        """Registra una venta del lote"""
        from decimal import Decimal
        cantidad = Decimal(str(cantidad))
        if cantidad <= self.cantidad_disponible:
            self.cantidad_vendida += cantidad
            self.save()
            return True
        return False

    def cerrar_lote(self, usuario=None):
        """Cierra el lote, registrando merma si hay sobrante"""
        if self.cantidad_disponible > 0:
            self.cantidad_merma = self.cantidad_disponible

            # Crear movimiento de merma
            MovimientoFlash.objects.create(
                lote=self,
                tipo='MERMA',
                cantidad=self.cantidad_merma,
                usuario=usuario,
                observaciones='Cierre de lote - producto no vendido'
            )

        self.activo = False
        self.fecha_cierre = timezone.now()
        self.save()


class MovimientoFlash(models.Model):
    """
    Movimientos específicos para productos no inventariables (flash).
    Separado de MovimientoStock para mantener reportes claros.
    """
    TIPO_CHOICES = [
        ('ADQUISICION', 'Adquisición'),
        ('VENTA', 'Venta'),
        ('MERMA', 'Merma/No vendido'),
    ]

    lote = models.ForeignKey(
        LoteDiario,
        on_delete=models.CASCADE,
        related_name='movimientos'
    )
    tipo = models.CharField(max_length=15, choices=TIPO_CHOICES)
    cantidad = models.DecimalField(max_digits=10, decimal_places=2)
    fecha = models.DateTimeField(auto_now_add=True)
    usuario = models.ForeignKey('auth.User', on_delete=models.SET_NULL, null=True)
    pedido = models.ForeignKey(
        'orders.Pedido',
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    observaciones = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Movimiento Flash'
        verbose_name_plural = 'Movimientos Flash'
        ordering = ['-fecha']

    def __str__(self):
        return f"{self.get_tipo_display()} - {self.lote.producto.nombre}: {self.cantidad}"

    @property
    def valor(self):
        """Valor monetario del movimiento"""
        return self.cantidad * self.lote.producto.precio
