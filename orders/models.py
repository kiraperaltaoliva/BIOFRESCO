from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from decimal import Decimal


class Camion(models.Model):
    """
    Modelo para gestionar los camiones de despacho.
    Permite asignar pedidos a camiones y controlar las entregas.
    """
    ESTADO_CHOICES = [
        ('DISPONIBLE', 'Disponible'),
        ('EN_RUTA', 'En Ruta'),
        ('MANTENCION', 'En Mantencion'),
        ('INACTIVO', 'Inactivo'),
    ]

    patente = models.CharField(
        max_length=10,
        unique=True,
        verbose_name='Patente'
    )
    nombre = models.CharField(
        max_length=50,
        blank=True,
        verbose_name='Nombre/Identificador',
        help_text='Ej: Camion Azul, Furgon 1'
    )
    capacidad_kg = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name='Capacidad (kg)'
    )
    estado = models.CharField(
        max_length=20,
        choices=ESTADO_CHOICES,
        default='DISPONIBLE',
        verbose_name='Estado'
    )
    conductor = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='Conductor Asignado'
    )
    telefono_conductor = models.CharField(
        max_length=20,
        blank=True,
        verbose_name='Telefono Conductor'
    )
    observaciones = models.TextField(
        blank=True,
        verbose_name='Observaciones'
    )
    activo = models.BooleanField(
        default=True,
        verbose_name='Activo'
    )

    # Auditoria
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Camion'
        verbose_name_plural = 'Camiones'
        ordering = ['patente']

    def __str__(self):
        if self.nombre:
            return f"{self.patente} - {self.nombre}"
        return self.patente

    @property
    def pedidos_en_ruta(self):
        """Retorna los pedidos actualmente asignados al camion en ruta"""
        return self.pedidos.filter(estado='EN_DESPACHO')

    def iniciar_ruta(self):
        """Marca el camion como en ruta"""
        self.estado = 'EN_RUTA'
        self.save()

    def finalizar_ruta(self):
        """Marca el camion como disponible al terminar la ruta"""
        self.estado = 'DISPONIBLE'
        self.save()


class Pedido(models.Model):
    """
    ESTADOS DEL PEDIDO:
    - RECIBIDO: Pedido recibido del cliente, pendiente de revision
    - APROBADO: Pedido aprobado por OPERADOR, listo para preparar
    - EN_PREPARACION: DESPACHO esta preparando el pedido
    - LISTO: Pedido preparado, esperando asignacion de camion
    - EN_DESPACHO: Pedido en camion, en camino al cliente
    - ENTREGADO: Pedido entregado al cliente
    - CANCELADO: Pedido cancelado
    """
    ESTADO_CHOICES = [
        ('RECIBIDO', 'Recibido'),
        ('APROBADO', 'Aprobado'),
        ('EN_PREPARACION', 'En Preparacion'),
        ('LISTO', 'Listo para Despacho'),
        ('EN_DESPACHO', 'En Despacho'),
        ('ENTREGADO', 'Entregado'),
        ('CANCELADO', 'Cancelado'),
    ]

    # Estados legacy para compatibilidad
    ESTADO_LEGACY_MAP = {
        'PENDIENTE': 'RECIBIDO',
        'CONFIRMADO': 'APROBADO',
        'PREPARANDO': 'EN_PREPARACION',
        'ENVIADO': 'EN_DESPACHO',
    }

    TIPO_ENTREGA_CHOICES = [
        ('NORMAL', 'Normal (24 horas)'),
        ('FLASH', 'Flash (urgente)'),
    ]

    cliente = models.ForeignKey('clients.Cliente', on_delete=models.CASCADE, related_name='pedidos')
    usuario = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='pedidos')
    numero_pedido = models.CharField(max_length=20, unique=True, editable=False)

    # Estado y fechas
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='RECIBIDO')
    tipo_entrega = models.CharField(max_length=10, choices=TIPO_ENTREGA_CHOICES, default='NORMAL')
    fecha_pedido = models.DateTimeField(auto_now_add=True)
    fecha_entrega_estimada = models.DateField(null=True, blank=True)
    fecha_entrega_real = models.DateTimeField(null=True, blank=True)

    # Despacho
    camion = models.ForeignKey(
        Camion,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='pedidos',
        verbose_name='Camion Asignado'
    )
    orden_entrega = models.PositiveIntegerField(
        null=True,
        blank=True,
        verbose_name='Orden de Entrega',
        help_text='Orden en la ruta del camion'
    )

    # Fechas de cambio de estado (auditoria)
    fecha_aprobacion = models.DateTimeField(null=True, blank=True)
    fecha_inicio_preparacion = models.DateTimeField(null=True, blank=True)
    fecha_listo = models.DateTimeField(null=True, blank=True)
    fecha_despacho = models.DateTimeField(null=True, blank=True)

    # Totales
    total_productos = models.IntegerField(default=0)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    # Observaciones
    observaciones = models.TextField(blank=True)
    motivo_rechazo = models.TextField(blank=True)
    notas_despacho = models.TextField(blank=True, verbose_name='Notas de Despacho')

    # Auditoría
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    usuario_actualiza = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='pedidos_actualizados')

    class Meta:
        verbose_name_plural = "Pedidos"
        ordering = ['-fecha_pedido']

    def __str__(self):
        return f"Pedido {self.numero_pedido} - {self.cliente.nombre_empresa}"

    def save(self, *args, **kwargs):
        if not self.numero_pedido:
            # Generar número de pedido automático
            last_pedido = Pedido.objects.order_by('-id').first()
            if last_pedido and last_pedido.numero_pedido:
                last_number = int(last_pedido.numero_pedido.split('-')[1])
                new_number = last_number + 1
            else:
                new_number = 1
            self.numero_pedido = f"PED-{new_number:06d}"
        super().save(*args, **kwargs)

    def calcular_totales(self):
        """Calcula los totales del pedido"""
        self.total_productos = self.detalles.count()
        self.subtotal = sum(detalle.subtotal for detalle in self.detalles.all())
        self.total = self.subtotal
        self.save()

    def aprobar_pedido(self, usuario=None):
        """
        Aprueba el pedido (OPERADOR/ADMIN).
        Verifica disponibilidad y descuenta stock/lote.
        """
        from inventory.models import MovimientoStock, MovimientoFlash

        if self.estado != 'RECIBIDO':
            return False, "El pedido no esta en estado RECIBIDO"

        # Verificar disponibilidad para todos los productos
        productos_sin_stock = []
        for detalle in self.detalles.all():
            producto = detalle.producto

            if producto.es_no_inventariable:
                lote = producto.get_lote_hoy()
                if not lote or lote.cantidad_disponible < detalle.cantidad:
                    productos_sin_stock.append(f"{producto.nombre} (Flash - sin lote disponible)")
            else:
                if producto.stock_actual < detalle.cantidad:
                    productos_sin_stock.append(f"{producto.nombre} (Stock: {producto.stock_actual}, Solicitado: {detalle.cantidad})")

        if productos_sin_stock:
            return False, f"Stock insuficiente: {', '.join(productos_sin_stock)}"

        # Descontar stock/lote y crear movimientos
        for detalle in self.detalles.all():
            producto = detalle.producto

            if producto.es_no_inventariable:
                lote = producto.get_lote_hoy()
                lote.cantidad_vendida += detalle.cantidad
                lote.save()

                MovimientoFlash.objects.create(
                    lote=lote,
                    tipo='VENTA',
                    cantidad=detalle.cantidad,
                    pedido=self,
                    observaciones=f"Venta - Pedido {self.numero_pedido}"
                )
            else:
                stock_anterior = producto.stock_actual
                producto.stock_actual -= detalle.cantidad
                producto.save()

                MovimientoStock.objects.create(
                    producto=producto,
                    tipo='SALIDA',
                    cantidad=detalle.cantidad,
                    stock_anterior=stock_anterior,
                    stock_nuevo=producto.stock_actual,
                    pedido=self,
                    observaciones=f"Venta - Pedido {self.numero_pedido}"
                )

        self.estado = 'APROBADO'
        self.fecha_aprobacion = timezone.now()
        if usuario:
            self.usuario_actualiza = usuario
        self.save()
        return True, "Pedido aprobado exitosamente"

    def iniciar_preparacion(self, usuario=None):
        """Inicia la preparacion del pedido (DESPACHO/ADMIN)"""
        if self.estado != 'APROBADO':
            return False, "El pedido debe estar APROBADO para iniciar preparacion"

        self.estado = 'EN_PREPARACION'
        self.fecha_inicio_preparacion = timezone.now()
        if usuario:
            self.usuario_actualiza = usuario
        self.save()
        return True, "Preparacion iniciada"

    def marcar_listo(self, usuario=None):
        """Marca el pedido como listo para despacho (DESPACHO/ADMIN)"""
        if self.estado != 'EN_PREPARACION':
            return False, "El pedido debe estar EN_PREPARACION"

        self.estado = 'LISTO'
        self.fecha_listo = timezone.now()
        if usuario:
            self.usuario_actualiza = usuario
        self.save()
        return True, "Pedido listo para despacho"

    def asignar_camion(self, camion, orden=None, usuario=None):
        """Asigna un camion al pedido y lo pone en despacho (DESPACHO/ADMIN)"""
        if self.estado != 'LISTO':
            return False, "El pedido debe estar LISTO para asignar camion"

        self.camion = camion
        self.orden_entrega = orden
        self.estado = 'EN_DESPACHO'
        self.fecha_despacho = timezone.now()
        if usuario:
            self.usuario_actualiza = usuario
        self.save()
        return True, f"Pedido asignado a {camion}"

    def marcar_entregado(self, usuario=None):
        """Marca el pedido como entregado (DESPACHO/ADMIN)"""
        if self.estado != 'EN_DESPACHO':
            return False, "El pedido debe estar EN_DESPACHO"

        self.estado = 'ENTREGADO'
        self.fecha_entrega_real = timezone.now()
        if usuario:
            self.usuario_actualiza = usuario
        self.save()
        return True, "Pedido entregado"

    def cancelar_pedido(self, motivo='', usuario=None):
        """
        Cancela el pedido (OPERADOR/ADMIN).
        Si el pedido ya estaba aprobado, devuelve el stock.
        """
        from inventory.models import MovimientoStock, MovimientoFlash

        if self.estado in ['ENTREGADO', 'CANCELADO']:
            return False, "No se puede cancelar un pedido entregado o ya cancelado"

        # Si ya se habia descontado stock (APROBADO o posterior), devolverlo
        if self.estado in ['APROBADO', 'EN_PREPARACION', 'LISTO', 'EN_DESPACHO']:
            for detalle in self.detalles.all():
                producto = detalle.producto

                if producto.es_no_inventariable:
                    lote = producto.get_lote_hoy()
                    if lote:
                        lote.cantidad_vendida -= detalle.cantidad
                        lote.save()

                        MovimientoFlash.objects.create(
                            lote=lote,
                            tipo='DEVOLUCION',
                            cantidad=detalle.cantidad,
                            pedido=self,
                            observaciones=f"Cancelacion - Pedido {self.numero_pedido}"
                        )
                else:
                    stock_anterior = producto.stock_actual
                    producto.stock_actual += detalle.cantidad
                    producto.save()

                    MovimientoStock.objects.create(
                        producto=producto,
                        tipo='ENTRADA',
                        cantidad=detalle.cantidad,
                        stock_anterior=stock_anterior,
                        stock_nuevo=producto.stock_actual,
                        pedido=self,
                        observaciones=f"Cancelacion - Pedido {self.numero_pedido}"
                    )

        self.estado = 'CANCELADO'
        self.motivo_rechazo = motivo
        if usuario:
            self.usuario_actualiza = usuario
        self.save()
        return True, "Pedido cancelado"

    # Metodo legacy para compatibilidad
    def confirmar_pedido(self):
        """DEPRECATED: Usar aprobar_pedido() en su lugar"""
        success, message = self.aprobar_pedido()
        return success

    def cambiar_estado_flexible(self, nuevo_estado, usuario=None, camion=None, orden_entrega=None, observaciones=''):
        """
        Cambia el estado del pedido de forma flexible (avanzar o retroceder).
        Maneja la logica de stock segun el cambio.

        Para OPERADOR, DESPACHO y ADMIN que necesitan corregir estados.
        """
        from inventory.models import MovimientoStock, MovimientoFlash

        if self.estado == nuevo_estado:
            return False, "El pedido ya tiene ese estado"

        if nuevo_estado == 'CANCELADO':
            return self.cancelar_pedido(observaciones, usuario)

        # Si el pedido actual NO tiene stock descontado y el nuevo estado SI lo requiere
        estados_con_stock = ['APROBADO', 'EN_PREPARACION', 'LISTO', 'EN_DESPACHO', 'ENTREGADO']
        estados_sin_stock = ['RECIBIDO', 'CANCELADO']

        actual_tiene_stock = self.estado in estados_con_stock
        nuevo_tiene_stock = nuevo_estado in estados_con_stock

        # Pasar de estado SIN stock a estado CON stock: descontar
        if not actual_tiene_stock and nuevo_tiene_stock:
            # Verificar disponibilidad
            productos_sin_stock = []
            for detalle in self.detalles.all():
                producto = detalle.producto
                if producto.es_no_inventariable:
                    lote = producto.get_lote_hoy()
                    if not lote or lote.cantidad_disponible < detalle.cantidad:
                        productos_sin_stock.append(f"{producto.nombre} (Flash)")
                else:
                    if producto.stock_actual < detalle.cantidad:
                        productos_sin_stock.append(f"{producto.nombre} (Stock: {producto.stock_actual})")

            if productos_sin_stock:
                return False, f"Stock insuficiente: {', '.join(productos_sin_stock)}"

            # Descontar stock
            for detalle in self.detalles.all():
                producto = detalle.producto
                if producto.es_no_inventariable:
                    lote = producto.get_lote_hoy()
                    lote.cantidad_vendida += detalle.cantidad
                    lote.save()
                    MovimientoFlash.objects.create(
                        lote=lote, tipo='VENTA', cantidad=detalle.cantidad,
                        pedido=self, observaciones=f"Cambio estado - {self.numero_pedido}"
                    )
                else:
                    stock_anterior = producto.stock_actual
                    producto.stock_actual -= detalle.cantidad
                    producto.save()
                    MovimientoStock.objects.create(
                        producto=producto, tipo='SALIDA', cantidad=detalle.cantidad,
                        stock_anterior=stock_anterior, stock_nuevo=producto.stock_actual,
                        pedido=self, observaciones=f"Cambio estado - {self.numero_pedido}"
                    )

        # Pasar de estado CON stock a estado SIN stock: devolver
        elif actual_tiene_stock and not nuevo_tiene_stock:
            for detalle in self.detalles.all():
                producto = detalle.producto
                if producto.es_no_inventariable:
                    lote = producto.get_lote_hoy()
                    if lote:
                        lote.cantidad_vendida -= detalle.cantidad
                        lote.save()
                        MovimientoFlash.objects.create(
                            lote=lote, tipo='DEVOLUCION', cantidad=detalle.cantidad,
                            pedido=self, observaciones=f"Retroceso estado - {self.numero_pedido}"
                        )
                else:
                    stock_anterior = producto.stock_actual
                    producto.stock_actual += detalle.cantidad
                    producto.save()
                    MovimientoStock.objects.create(
                        producto=producto, tipo='ENTRADA', cantidad=detalle.cantidad,
                        stock_anterior=stock_anterior, stock_nuevo=producto.stock_actual,
                        pedido=self, observaciones=f"Retroceso estado - {self.numero_pedido}"
                    )

        # Actualizar fechas segun el estado
        estado_anterior = self.estado
        self.estado = nuevo_estado
        now = timezone.now()

        if nuevo_estado == 'APROBADO':
            self.fecha_aprobacion = now
        elif nuevo_estado == 'EN_PREPARACION':
            self.fecha_inicio_preparacion = now
        elif nuevo_estado == 'LISTO':
            self.fecha_listo = now
        elif nuevo_estado == 'EN_DESPACHO':
            self.fecha_despacho = now
            if camion:
                self.camion = camion
                self.orden_entrega = orden_entrega
        elif nuevo_estado == 'ENTREGADO':
            self.fecha_entrega_real = now
        elif nuevo_estado == 'RECIBIDO':
            # Limpiar fechas si vuelve a recibido
            self.fecha_aprobacion = None

        if usuario:
            self.usuario_actualiza = usuario
        if observaciones:
            self.notas_despacho = observaciones

        self.save()
        return True, f"Estado cambiado de {estado_anterior} a {nuevo_estado}"


class DetallePedido(models.Model):
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name='detalles')
    producto = models.ForeignKey('inventory.Producto', on_delete=models.PROTECT)
    cantidad = models.DecimalField(max_digits=10, decimal_places=2)
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, editable=False)

    class Meta:
        verbose_name_plural = "Detalles de Pedido"

    def __str__(self):
        return f"{self.pedido.numero_pedido} - {self.producto.nombre}"

    def save(self, *args, **kwargs):
        # Calcular subtotal automáticamente
        self.subtotal = self.cantidad * self.precio_unitario
        super().save(*args, **kwargs)
