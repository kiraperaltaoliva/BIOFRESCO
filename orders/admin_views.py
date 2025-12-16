from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Q, Count
from orders.models import Pedido, DetallePedido, Camion
from orders.forms import PedidoForm, PedidoEstadoForm
from django.core.paginator import Paginator
from users.decorators import require_role, require_ver_pedidos, require_pedidos_access, require_despacho_access


@require_ver_pedidos
def pedido_lista(request):
    """
    Lista de pedidos con filtros.
    Todos los roles pueden ver, pero con diferentes permisos de accion.
    """
    pedidos = Pedido.objects.select_related('cliente', 'camion').all()

    # Busqueda
    query = request.GET.get('q')
    if query:
        pedidos = pedidos.filter(
            Q(numero_pedido__icontains=query) |
            Q(cliente__nombre_empresa__icontains=query)
        )

    # Filtros
    estado = request.GET.get('estado')
    if estado:
        pedidos = pedidos.filter(estado=estado)

    cliente_id = request.GET.get('cliente')
    if cliente_id:
        pedidos = pedidos.filter(cliente_id=cliente_id)

    # Filtro por fechas
    fecha_desde = request.GET.get('fecha_desde')
    fecha_hasta = request.GET.get('fecha_hasta')
    if fecha_desde:
        pedidos = pedidos.filter(fecha_pedido__date__gte=fecha_desde)
    if fecha_hasta:
        pedidos = pedidos.filter(fecha_pedido__date__lte=fecha_hasta)

    # Contadores por estado
    total_recibidos = Pedido.objects.filter(estado='RECIBIDO').count()
    total_aprobados = Pedido.objects.filter(estado='APROBADO').count()
    total_preparacion = Pedido.objects.filter(estado='EN_PREPARACION').count()
    total_listos = Pedido.objects.filter(estado='LISTO').count()
    total_en_despacho = Pedido.objects.filter(estado='EN_DESPACHO').count()
    total_entregados = Pedido.objects.filter(estado='ENTREGADO').count()
    total_cancelados = Pedido.objects.filter(estado='CANCELADO').count()

    # Paginacion
    paginator = Paginator(pedidos, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'estados': Pedido.ESTADO_CHOICES,
        'query': query,
        'total_recibidos': total_recibidos,
        'total_aprobados': total_aprobados,
        'total_preparacion': total_preparacion,
        'total_listos': total_listos,
        'total_en_despacho': total_en_despacho,
        'total_entregados': total_entregados,
        'total_cancelados': total_cancelados,
    }

    return render(request, 'orders/admin/pedido_lista.html', context)


@require_ver_pedidos
def pedido_detalle(request, pk):
    """Detalle de un pedido - todos los roles pueden ver"""
    pedido = get_object_or_404(Pedido.objects.select_related('cliente', 'camion'), pk=pk)
    detalles = pedido.detalles.select_related('producto').all()

    # Calcular cantidad total
    total_cantidad = sum(d.cantidad for d in detalles)

    context = {
        'pedido': pedido,
        'detalles': detalles,
        'total_cantidad': total_cantidad,
    }

    return render(request, 'orders/admin/pedido_detalle.html', context)


@require_role('ADMIN', 'OPERADOR', 'DESPACHO')
def pedido_cambiar_estado(request, pk):
    """
    Cambiar estado de un pedido de forma FLEXIBLE.
    Permite avanzar Y retroceder estados segun necesidad.

    OPERADOR/ADMIN: Pueden cambiar cualquier estado
    DESPACHO: Puede cambiar estados de preparacion y despacho
    """
    pedido = get_object_or_404(Pedido, pk=pk)
    camiones = Camion.objects.filter(activo=True, estado='DISPONIBLE')
    usuario = request.user
    rol = usuario.profile.rol if hasattr(usuario, 'profile') else 'ADMIN'

    # Estados permitidos segun rol
    if rol == 'DESPACHO':
        estados_permitidos = ['EN_PREPARACION', 'LISTO', 'EN_DESPACHO', 'ENTREGADO', 'APROBADO']
    else:  # OPERADOR, ADMIN
        estados_permitidos = [e[0] for e in Pedido.ESTADO_CHOICES]

    if request.method == 'POST':
        nuevo_estado = request.POST.get('estado')
        observaciones = request.POST.get('observaciones', '')

        # Verificar permiso
        if nuevo_estado not in estados_permitidos:
            messages.error(request, 'No tienes permiso para cambiar a ese estado.')
            return redirect('admin_pedido_detalle', pk=pedido.pk)

        # Manejar camion si es EN_DESPACHO
        camion = None
        orden_entrega = None
        if nuevo_estado == 'EN_DESPACHO':
            camion_id = request.POST.get('camion')
            if camion_id:
                camion = get_object_or_404(Camion, pk=camion_id)
                orden_entrega = request.POST.get('orden_entrega')

        # Usar el metodo flexible
        success, msg = pedido.cambiar_estado_flexible(
            nuevo_estado=nuevo_estado,
            usuario=usuario,
            camion=camion,
            orden_entrega=orden_entrega,
            observaciones=observaciones
        )

        if success:
            messages.success(request, msg)
        else:
            messages.error(request, msg)

        return redirect('admin_pedido_detalle', pk=pedido.pk)

    # Determinar estados disponibles para mostrar en el formulario
    estados_disponibles = [(e[0], e[1]) for e in Pedido.ESTADO_CHOICES if e[0] in estados_permitidos and e[0] != pedido.estado]

    context = {
        'pedido': pedido,
        'camiones': camiones,
        'estados_disponibles': estados_disponibles,
        'rol': rol,
    }
    return render(request, 'orders/admin/pedido_cambiar_estado.html', context)


@require_pedidos_access
def pedido_confirmar(request, pk):
    """
    Aprobar pedido y descontar stock.
    Solo OPERADOR y ADMIN.
    """
    pedido = get_object_or_404(Pedido, pk=pk)

    if request.method == 'POST':
        success, msg = pedido.aprobar_pedido(request.user)
        if success:
            messages.success(request, f'Pedido {pedido.numero_pedido} aprobado. Stock descontado.')
        else:
            messages.error(request, msg)
        return redirect('admin_pedido_detalle', pk=pedido.pk)

    context = {'pedido': pedido}
    return render(request, 'orders/admin/pedido_confirmar.html', context)


@require_pedidos_access
def pedido_cancelar(request, pk):
    """
    Cancelar pedido.
    Solo OPERADOR y ADMIN.
    Si el pedido ya estaba aprobado, devuelve el stock.
    """
    pedido = get_object_or_404(Pedido, pk=pk)

    if request.method == 'POST':
        motivo = request.POST.get('motivo', '')
        success, msg = pedido.cancelar_pedido(motivo, request.user)
        if success:
            messages.success(request, f'Pedido {pedido.numero_pedido} cancelado.')
        else:
            messages.error(request, msg)
        return redirect('admin_pedido_detalle', pk=pedido.pk)

    return redirect('admin_pedido_detalle', pk=pedido.pk)


# ============================================
# CRUD CAMIONES
# ============================================

@require_role('ADMIN')
def camion_lista(request):
    """Lista de camiones con filtros por estado."""
    camiones = Camion.objects.all()

    # Filtro por estado
    estado = request.GET.get('estado')
    if estado:
        camiones = camiones.filter(estado=estado)

    # Filtro por activo/inactivo
    activo = request.GET.get('activo')
    if activo == '1':
        camiones = camiones.filter(activo=True)
    elif activo == '0':
        camiones = camiones.filter(activo=False)

    # Busqueda
    query = request.GET.get('q')
    if query:
        camiones = camiones.filter(
            Q(patente__icontains=query) |
            Q(nombre__icontains=query) |
            Q(conductor__icontains=query)
        )

    # Contadores
    total_disponibles = Camion.objects.filter(estado='DISPONIBLE', activo=True).count()
    total_en_ruta = Camion.objects.filter(estado='EN_RUTA', activo=True).count()
    total_mantencion = Camion.objects.filter(estado='MANTENCION', activo=True).count()
    total_inactivos = Camion.objects.filter(activo=False).count()

    context = {
        'camiones': camiones,
        'estados': Camion.ESTADO_CHOICES,
        'query': query or '',
        'total_disponibles': total_disponibles,
        'total_en_ruta': total_en_ruta,
        'total_mantencion': total_mantencion,
        'total_inactivos': total_inactivos,
    }

    return render(request, 'orders/admin/camion_lista.html', context)


@require_role('ADMIN')
def camion_crear(request):
    """Crear un nuevo camion."""
    if request.method == 'POST':
        patente = request.POST.get('patente', '').upper().strip()
        nombre = request.POST.get('nombre', '').strip()
        capacidad_kg = request.POST.get('capacidad_kg')
        conductor = request.POST.get('conductor', '').strip()
        telefono_conductor = request.POST.get('telefono_conductor', '').strip()
        observaciones = request.POST.get('observaciones', '').strip()

        # Validaciones
        if not patente:
            messages.error(request, 'La patente es obligatoria.')
            return render(request, 'orders/admin/camion_form.html', {'accion': 'Crear'})

        if Camion.objects.filter(patente=patente).exists():
            messages.error(request, f'Ya existe un camion con la patente {patente}.')
            return render(request, 'orders/admin/camion_form.html', {'accion': 'Crear'})

        camion = Camion.objects.create(
            patente=patente,
            nombre=nombre,
            capacidad_kg=capacidad_kg if capacidad_kg else None,
            conductor=conductor,
            telefono_conductor=telefono_conductor,
            observaciones=observaciones,
        )

        messages.success(request, f'Camion {camion.patente} creado exitosamente.')
        return redirect('admin_camion_lista')

    return render(request, 'orders/admin/camion_form.html', {'accion': 'Crear'})


@require_role('ADMIN')
def camion_editar(request, pk):
    """Editar un camion existente."""
    camion = get_object_or_404(Camion, pk=pk)

    if request.method == 'POST':
        patente = request.POST.get('patente', '').upper().strip()
        nombre = request.POST.get('nombre', '').strip()
        capacidad_kg = request.POST.get('capacidad_kg')
        conductor = request.POST.get('conductor', '').strip()
        telefono_conductor = request.POST.get('telefono_conductor', '').strip()
        observaciones = request.POST.get('observaciones', '').strip()

        # Validaciones
        if not patente:
            messages.error(request, 'La patente es obligatoria.')
            return render(request, 'orders/admin/camion_form.html', {'camion': camion, 'accion': 'Editar'})

        if Camion.objects.filter(patente=patente).exclude(pk=pk).exists():
            messages.error(request, f'Ya existe otro camion con la patente {patente}.')
            return render(request, 'orders/admin/camion_form.html', {'camion': camion, 'accion': 'Editar'})

        camion.patente = patente
        camion.nombre = nombre
        camion.capacidad_kg = capacidad_kg if capacidad_kg else None
        camion.conductor = conductor
        camion.telefono_conductor = telefono_conductor
        camion.observaciones = observaciones
        camion.save()

        messages.success(request, f'Camion {camion.patente} actualizado.')
        return redirect('admin_camion_lista')

    return render(request, 'orders/admin/camion_form.html', {'camion': camion, 'accion': 'Editar'})


@require_role('ADMIN')
def camion_cambiar_estado(request, pk):
    """Cambiar el estado de un camion (disponible, en ruta, mantencion)."""
    camion = get_object_or_404(Camion, pk=pk)

    if request.method == 'POST':
        nuevo_estado = request.POST.get('estado')

        if nuevo_estado not in dict(Camion.ESTADO_CHOICES):
            messages.error(request, 'Estado no valido.')
            return redirect('admin_camion_lista')

        # Si pasa a EN_RUTA, verificar que tenga pedidos asignados (opcional)
        estado_anterior = camion.estado
        camion.estado = nuevo_estado
        camion.save()

        messages.success(request, f'Camion {camion.patente}: {estado_anterior} → {nuevo_estado}')
        return redirect('admin_camion_lista')

    context = {
        'camion': camion,
        'estados': Camion.ESTADO_CHOICES,
    }
    return render(request, 'orders/admin/camion_cambiar_estado.html', context)


@require_role('ADMIN')
def camion_toggle_activo(request, pk):
    """Activar/desactivar un camion."""
    camion = get_object_or_404(Camion, pk=pk)

    if request.method == 'POST':
        camion.activo = not camion.activo
        camion.save()

        estado = 'activado' if camion.activo else 'desactivado'
        messages.success(request, f'Camion {camion.patente} {estado}.')

    return redirect('admin_camion_lista')
