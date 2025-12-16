from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from orders.models import Pedido, DetallePedido
from clients.models import Cliente
from inventory.models import Producto, LoteDiario
from decimal import Decimal
import json
from users.decorators import require_sales_access


@require_sales_access
def pedido_crear_paso1(request):
    """Paso 1: Seleccionar cliente"""
    clientes = Cliente.objects.filter(activo=True).order_by('nombre_empresa')

    if request.method == 'POST':
        cliente_id = request.POST.get('cliente_id')
        if cliente_id:
            request.session['pedido_cliente_id'] = cliente_id
            return redirect('admin_pedido_crear_paso2')
        messages.error(request, 'Debes seleccionar un cliente')

    context = {'clientes': clientes}
    return render(request, 'orders/admin/crear_pedido_paso1.html', context)


@require_sales_access
def pedido_crear_paso2(request):
    """Paso 2: Agregar productos al pedido"""
    cliente_id = request.session.get('pedido_cliente_id')
    if not cliente_id:
        return redirect('admin_pedido_crear_paso1')

    cliente = get_object_or_404(Cliente, id=cliente_id, activo=True)

    # Productos inventariables con stock > 0
    productos_inventariables = Producto.objects.filter(
        activo=True,
        tipo_producto='INVENTARIABLE',
        stock_actual__gt=0
    ).order_by('nombre')

    # Productos flash con lote activo hoy
    hoy = timezone.now().date()
    lotes_activos = LoteDiario.objects.filter(
        fecha=hoy,
        activo=True,
        producto__activo=True
    ).select_related('producto')

    # Crear lista de productos flash disponibles
    productos_flash = []
    for lote in lotes_activos:
        if lote.cantidad_disponible > 0:
            productos_flash.append({
                'producto': lote.producto,
                'lote': lote,
                'cantidad_disponible': lote.cantidad_disponible
            })

    # Obtener carrito de la sesion
    carrito = request.session.get('pedido_carrito', {})

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'agregar':
            producto_id = request.POST.get('producto_id')
            cantidad = request.POST.get('cantidad')

            try:
                producto = Producto.objects.get(id=producto_id, activo=True)
                cantidad = Decimal(cantidad)

                # Verificar disponibilidad segun tipo de producto
                if producto.es_no_inventariable:
                    # Producto flash: verificar lote diario
                    lote = producto.get_lote_hoy()
                    if not lote:
                        messages.error(request, f'{producto.nombre} no tiene lote disponible hoy')
                    elif cantidad > lote.cantidad_disponible:
                        messages.error(request, f'Cantidad insuficiente para {producto.nombre}. Disponible: {lote.cantidad_disponible}')
                    else:
                        carrito[producto_id] = {
                            'nombre': producto.nombre,
                            'cantidad': float(cantidad),
                            'precio': float(producto.precio),
                            'subtotal': float(cantidad * producto.precio),
                            'unidad': producto.get_unidad_display(),
                            'es_flash': True
                        }
                        request.session['pedido_carrito'] = carrito
                        messages.success(request, f'{producto.nombre} (Flash) agregado al pedido')
                else:
                    # Producto inventariable: verificar stock
                    if cantidad > producto.stock_actual:
                        messages.error(request, f'Stock insuficiente para {producto.nombre}. Disponible: {producto.stock_actual}')
                    else:
                        carrito[producto_id] = {
                            'nombre': producto.nombre,
                            'cantidad': float(cantidad),
                            'precio': float(producto.precio),
                            'subtotal': float(cantidad * producto.precio),
                            'unidad': producto.get_unidad_display(),
                            'es_flash': False
                        }
                        request.session['pedido_carrito'] = carrito
                        messages.success(request, f'{producto.nombre} agregado al pedido')
            except (Producto.DoesNotExist, ValueError):
                messages.error(request, 'Error al agregar producto')

        elif action == 'eliminar':
            producto_id = request.POST.get('producto_id')
            if producto_id in carrito:
                del carrito[producto_id]
                request.session['pedido_carrito'] = carrito
                messages.success(request, 'Producto eliminado del pedido')

        elif action == 'finalizar':
            if carrito:
                return redirect('admin_pedido_crear_paso3')
            else:
                messages.error(request, 'Debes agregar al menos un producto')

    # Calcular totales
    total = sum(item['subtotal'] for item in carrito.values())

    context = {
        'cliente': cliente,
        'productos': productos_inventariables,
        'productos_flash': productos_flash,
        'carrito': carrito,
        'total': total,
    }
    return render(request, 'orders/admin/crear_pedido_paso2.html', context)


@require_sales_access
def pedido_crear_paso3(request):
    """Paso 3: Confirmar y crear el pedido"""
    cliente_id = request.session.get('pedido_cliente_id')
    carrito = request.session.get('pedido_carrito', {})

    if not cliente_id or not carrito:
        return redirect('admin_pedido_crear_paso1')

    cliente = get_object_or_404(Cliente, id=cliente_id, activo=True)

    # Calcular totales
    total = sum(item['subtotal'] for item in carrito.values())

    if request.method == 'POST':
        try:
            with transaction.atomic():
                # Crear pedido
                pedido = Pedido.objects.create(
                    cliente=cliente,
                    usuario=request.user,
                    estado='PENDIENTE',
                    observaciones=request.POST.get('observaciones', '')
                )

                # Crear detalles del pedido
                for producto_id, item in carrito.items():
                    producto = Producto.objects.get(id=producto_id)

                    DetallePedido.objects.create(
                        pedido=pedido,
                        producto=producto,
                        cantidad=Decimal(str(item['cantidad'])),
                        precio_unitario=Decimal(str(item['precio']))
                    )

                # Calcular totales del pedido
                pedido.calcular_totales()

                # Confirmar el pedido si se solicitó
                if request.POST.get('confirmar') == 'si':
                    if pedido.confirmar_pedido():
                        messages.success(request, f'Pedido {pedido.numero_pedido} creado y confirmado. Stock actualizado.')
                    else:
                        raise Exception('Error al confirmar el pedido')
                else:
                    messages.success(request, f'Pedido {pedido.numero_pedido} creado exitosamente.')

                # Limpiar sesión
                del request.session['pedido_cliente_id']
                del request.session['pedido_carrito']

                return redirect('admin_pedido_detalle', pk=pedido.pk)

        except Exception as e:
            messages.error(request, f'Error al crear el pedido: {str(e)}')

    context = {
        'cliente': cliente,
        'carrito': carrito,
        'total': total,
    }
    return render(request, 'orders/admin/crear_pedido_paso3.html', context)


@require_sales_access
def pedido_cancelar_creacion(request):
    """Cancelar la creación del pedido"""
    if 'pedido_cliente_id' in request.session:
        del request.session['pedido_cliente_id']
    if 'pedido_carrito' in request.session:
        del request.session['pedido_carrito']

    messages.info(request, 'Creación de pedido cancelada')
    return redirect('admin_pedido_lista')
