from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from .models import Producto, Alerta, HistorialPrecio

@receiver(post_save, sender=Producto)
def crear_alertas_producto(sender, instance, created, **kwargs):
    """
    Crea alertas automáticas cuando:
    - El stock está bajo
    - El producto está próximo a vencer (5 días o menos)
    - El producto está vencido
    """
    # Desactivar alertas antiguas del mismo tipo para este producto
    if instance.stock_bajo:
        # Desactivar alertas anteriores de stock bajo
        Alerta.objects.filter(
            producto=instance,
            tipo='STOCK_BAJO',
            activa=True
        ).update(activa=False)

        # Crear nueva alerta de stock bajo
        Alerta.objects.create(
            tipo='STOCK_BAJO',
            producto=instance,
            mensaje=f"Stock bajo: {instance.nombre} tiene {instance.stock_actual} {instance.unidad}. Mínimo: {instance.stock_minimo}"
        )

    if instance.proximo_a_vencer:
        # Desactivar alertas anteriores de próximo a vencer
        Alerta.objects.filter(
            producto=instance,
            tipo='PROXIMO_VENCER',
            activa=True
        ).update(activa=False)

        dias = instance.dias_para_vencer
        Alerta.objects.create(
            tipo='PROXIMO_VENCER',
            producto=instance,
            mensaje=f"Próximo a vencer: {instance.nombre} vence en {dias} día(s)"
        )

    if instance.vencido:
        # Desactivar alertas anteriores de vencido
        Alerta.objects.filter(
            producto=instance,
            tipo='VENCIDO',
            activa=True
        ).update(activa=False)

        Alerta.objects.create(
            tipo='VENCIDO',
            producto=instance,
            mensaje=f"Producto vencido: {instance.nombre} venció el {instance.fecha_vencimiento}"
        )


@receiver(pre_save, sender=Producto)
def registrar_cambio_precio(sender, instance, **kwargs):
    """
    Registra los cambios de precio en el historial
    """
    if instance.pk:  # Solo si el producto ya existe
        try:
            producto_anterior = Producto.objects.get(pk=instance.pk)
            if producto_anterior.precio != instance.precio:
                HistorialPrecio.objects.create(
                    producto=instance,
                    precio_anterior=producto_anterior.precio,
                    precio_nuevo=instance.precio
                )
        except Producto.DoesNotExist:
            pass
