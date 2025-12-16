from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Q
from django.utils import timezone
from inventory.models import Producto, Categoria, Proveedor, Merma, MovimientoStock, LoteDiario, MovimientoFlash
from inventory.forms import ProductoForm, CategoriaForm, ProveedorForm, MermaForm, MovimientoStockForm, LoteDiarioForm
from django.core.paginator import Paginator
from users.decorators import require_role, require_inventory_access, require_compras_access


# ========== PRODUCTOS ==========

@require_inventory_access
def producto_lista(request):
    """Lista de productos con búsqueda y filtros"""
    productos = Producto.objects.select_related('categoria', 'proveedor').all()

    # Búsqueda
    query = request.GET.get('q')
    if query:
        productos = productos.filter(
            Q(nombre__icontains=query) |
            Q(descripcion__icontains=query) |
            Q(categoria__nombre__icontains=query)
        )

    # Filtros
    categoria_id = request.GET.get('categoria')
    if categoria_id:
        productos = productos.filter(categoria_id=categoria_id)

    temporada = request.GET.get('temporada')
    if temporada:
        productos = productos.filter(temporada=temporada)

    activo = request.GET.get('activo')
    if activo:
        productos = productos.filter(activo=(activo == 'true'))

    # Ordenamiento
    orden = request.GET.get('orden', 'nombre')
    productos = productos.order_by(orden)

    # Paginación
    paginator = Paginator(productos, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'categorias': Categoria.objects.all(),
        'temporadas': Producto.TEMPORADA_CHOICES,
        'query': query,
    }

    return render(request, 'inventory/admin/producto_lista.html', context)


@require_inventory_access
def producto_detalle(request, pk):
    """Detalle de un producto"""
    producto = get_object_or_404(Producto, pk=pk)
    movimientos = producto.movimientos.all()[:20]

    context = {
        'producto': producto,
        'movimientos': movimientos,
    }

    return render(request, 'inventory/admin/producto_detalle.html', context)


@require_inventory_access
def producto_crear(request):
    """Crear nuevo producto"""
    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES)
        if form.is_valid():
            producto = form.save()
            messages.success(request, f'Producto "{producto.nombre}" creado exitosamente.')
            return redirect('admin_producto_detalle', pk=producto.pk)
    else:
        form = ProductoForm()

    context = {'form': form, 'accion': 'Crear'}
    return render(request, 'inventory/admin/producto_form.html', context)


@require_inventory_access
def producto_editar(request, pk):
    """Editar producto existente"""
    producto = get_object_or_404(Producto, pk=pk)

    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES, instance=producto)
        if form.is_valid():
            form.save()
            messages.success(request, f'Producto "{producto.nombre}" actualizado exitosamente.')
            return redirect('admin_producto_detalle', pk=producto.pk)
    else:
        form = ProductoForm(instance=producto)

    context = {'form': form, 'producto': producto, 'accion': 'Editar'}
    return render(request, 'inventory/admin/producto_form.html', context)


@require_inventory_access
def producto_eliminar(request, pk):
    """Eliminar (desactivar) producto"""
    producto = get_object_or_404(Producto, pk=pk)

    if request.method == 'POST':
        producto.activo = False
        producto.save()
        messages.success(request, f'Producto "{producto.nombre}" desactivado exitosamente.')
        return redirect('admin_producto_lista')

    context = {'producto': producto}
    return render(request, 'inventory/admin/producto_confirmar_eliminar.html', context)


# ========== CATEGORÍAS ==========

@require_inventory_access
def categoria_lista(request):
    """Lista de categorías"""
    categorias = Categoria.objects.all().order_by('nombre')

    context = {'categorias': categorias}
    return render(request, 'inventory/admin/categoria_lista.html', context)


@require_inventory_access
def categoria_crear(request):
    """Crear nueva categoría"""
    if request.method == 'POST':
        form = CategoriaForm(request.POST)
        if form.is_valid():
            categoria = form.save()
            messages.success(request, f'Categoría "{categoria.nombre}" creada exitosamente.')
            return redirect('admin_categoria_lista')
    else:
        form = CategoriaForm()

    context = {'form': form, 'accion': 'Crear'}
    return render(request, 'inventory/admin/categoria_form.html', context)


@require_inventory_access
def categoria_editar(request, pk):
    """Editar categoría"""
    categoria = get_object_or_404(Categoria, pk=pk)

    if request.method == 'POST':
        form = CategoriaForm(request.POST, instance=categoria)
        if form.is_valid():
            form.save()
            messages.success(request, f'Categoría "{categoria.nombre}" actualizada exitosamente.')
            return redirect('admin_categoria_lista')
    else:
        form = CategoriaForm(instance=categoria)

    context = {'form': form, 'categoria': categoria, 'accion': 'Editar'}
    return render(request, 'inventory/admin/categoria_form.html', context)


# ========== PROVEEDORES ==========

@require_compras_access
def proveedor_lista(request):
    """Lista de proveedores"""
    proveedores = Proveedor.objects.all().order_by('nombre')

    # Búsqueda
    query = request.GET.get('q', '')
    if query:
        proveedores = proveedores.filter(
            Q(nombre__icontains=query) |
            Q(contacto__icontains=query) |
            Q(telefono__icontains=query) |
            Q(email__icontains=query)
        )

    # Paginación
    paginator = Paginator(proveedores, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'query': query,
    }
    return render(request, 'inventory/admin/proveedor_lista.html', context)


@require_inventory_access
def proveedor_crear(request):
    """Crear nuevo proveedor"""
    if request.method == 'POST':
        form = ProveedorForm(request.POST)
        if form.is_valid():
            proveedor = form.save()
            messages.success(request, f'Proveedor "{proveedor.nombre}" creado exitosamente.')
            return redirect('admin_proveedor_lista')
    else:
        form = ProveedorForm()

    context = {'form': form, 'accion': 'Crear'}
    return render(request, 'inventory/admin/proveedor_form.html', context)


@require_inventory_access
def proveedor_editar(request, pk):
    """Editar proveedor"""
    proveedor = get_object_or_404(Proveedor, pk=pk)

    if request.method == 'POST':
        form = ProveedorForm(request.POST, instance=proveedor)
        if form.is_valid():
            form.save()
            messages.success(request, f'Proveedor "{proveedor.nombre}" actualizado exitosamente.')
            return redirect('admin_proveedor_lista')
    else:
        form = ProveedorForm(instance=proveedor)

    context = {'form': form, 'proveedor': proveedor, 'accion': 'Editar'}
    return render(request, 'inventory/admin/proveedor_form.html', context)


# ========== MOVIMIENTOS DE STOCK ==========

@require_inventory_access
def movimiento_lista(request):
    """Lista de movimientos de stock"""
    movimientos = MovimientoStock.objects.select_related('producto', 'usuario').all()

    # Filtros
    tipo = request.GET.get('tipo')
    if tipo:
        movimientos = movimientos.filter(tipo=tipo)

    producto_id = request.GET.get('producto')
    if producto_id:
        movimientos = movimientos.filter(producto_id=producto_id)

    # Paginación
    paginator = Paginator(movimientos, 30)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'tipos': MovimientoStock.TIPO_CHOICES,
        'productos': Producto.objects.filter(activo=True).order_by('nombre'),
    }

    return render(request, 'inventory/admin/movimiento_lista.html', context)


@require_inventory_access
def movimiento_crear(request):
    """Crear nuevo movimiento de stock"""
    if request.method == 'POST':
        form = MovimientoStockForm(request.POST, user=request.user)
        if form.is_valid():
            movimiento = form.save()
            messages.success(request, f'Movimiento de stock registrado exitosamente.')
            return redirect('admin_movimiento_lista')
    else:
        form = MovimientoStockForm(user=request.user)

    context = {'form': form}
    return render(request, 'inventory/admin/movimiento_form.html', context)


# ========== MERMAS ==========

@require_inventory_access
def merma_lista(request):
    """Lista de mermas"""
    mermas = Merma.objects.select_related('producto', 'usuario').all()

    # Paginación
    paginator = Paginator(mermas, 30)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {'page_obj': page_obj}
    return render(request, 'inventory/admin/merma_lista.html', context)


@require_inventory_access
def merma_crear(request):
    """Crear nueva merma"""
    if request.method == 'POST':
        form = MermaForm(request.POST)
        if form.is_valid():
            merma = form.save(commit=False)
            merma.usuario = request.user
            merma.save()

            # Crear movimiento de stock
            MovimientoStock.objects.create(
                producto=merma.producto,
                tipo='MERMA',
                cantidad=merma.cantidad,
                stock_anterior=merma.producto.stock_actual + merma.cantidad,
                stock_nuevo=merma.producto.stock_actual,
                usuario=request.user,
                observaciones=f'Merma: {merma.get_motivo_display()}'
            )

            # Descontar stock
            merma.producto.stock_actual -= merma.cantidad
            merma.producto.save()

            messages.success(request, f'Merma registrada exitosamente.')
            return redirect('admin_merma_lista')
    else:
        form = MermaForm()

    productos = Producto.objects.filter(activo=True)
    context = {'form': form, 'productos': productos}
    return render(request, 'inventory/admin/merma_form.html', context)


@require_inventory_access
def merma_editar(request, pk):
    """Editar merma existente"""
    merma = get_object_or_404(Merma, pk=pk)
    cantidad_original = merma.cantidad
    producto = merma.producto

    if request.method == 'POST':
        form = MermaForm(request.POST, instance=merma)
        if form.is_valid():
            # Calcular diferencia de cantidad
            nueva_cantidad = form.cleaned_data['cantidad']
            diferencia = nueva_cantidad - cantidad_original

            # Actualizar merma
            merma = form.save(commit=True)

            # Ajustar stock del producto
            producto.stock_actual -= diferencia
            producto.save()

            # Crear movimiento de ajuste
            if diferencia != 0:
                MovimientoStock.objects.create(
                    producto=producto,
                    tipo='AJUSTE',
                    cantidad=abs(diferencia),
                    stock_anterior=producto.stock_actual + diferencia,
                    stock_nuevo=producto.stock_actual,
                    usuario=request.user,
                    observaciones=f'Ajuste por edición de merma: {merma.get_motivo_display()}'
                )

            messages.success(request, 'Merma actualizada exitosamente.')
            return redirect('admin_merma_lista')
    else:
        form = MermaForm(instance=merma)

    productos = Producto.objects.filter(activo=True)
    context = {'form': form, 'merma': merma, 'editar': True, 'productos': productos}
    return render(request, 'inventory/admin/merma_form.html', context)


@require_inventory_access
def merma_eliminar(request, pk):
    """Eliminar merma y restaurar stock"""
    merma = get_object_or_404(Merma, pk=pk)
    producto = merma.producto
    cantidad = merma.cantidad

    if request.method == 'POST':
        # Restaurar stock
        producto.stock_actual += cantidad
        producto.save()

        # Crear movimiento de ajuste
        MovimientoStock.objects.create(
            producto=producto,
            tipo='AJUSTE',
            cantidad=cantidad,
            stock_anterior=producto.stock_actual - cantidad,
            stock_nuevo=producto.stock_actual,
            usuario=request.user,
            observaciones=f'Ajuste por eliminación de merma: {merma.get_motivo_display()}'
        )

        merma.delete()
        messages.success(request, 'Merma eliminada y stock restaurado exitosamente.')
        return redirect('admin_merma_lista')

    context = {'merma': merma}
    return render(request, 'inventory/admin/merma_confirmar_eliminar.html', context)


# ========== LOTES DIARIOS (Productos Flash) ==========

@require_inventory_access
def lote_diario_lista(request):
    """Lista de lotes diarios con filtros por fecha y estado"""
    lotes = LoteDiario.objects.select_related('producto', 'usuario').all()

    # Filtro por fecha
    fecha = request.GET.get('fecha')
    if fecha:
        lotes = lotes.filter(fecha=fecha)
    else:
        # Por defecto mostrar lotes de hoy
        hoy = timezone.now().date()
        lotes = lotes.filter(fecha=hoy)

    # Filtro por estado
    estado = request.GET.get('estado')
    if estado == 'activo':
        lotes = lotes.filter(activo=True)
    elif estado == 'cerrado':
        lotes = lotes.filter(activo=False)

    # Filtro por producto
    producto_id = request.GET.get('producto')
    if producto_id:
        lotes = lotes.filter(producto_id=producto_id)

    # Ordenamiento
    lotes = lotes.order_by('-fecha', '-fecha_creacion')

    # Paginación
    paginator = Paginator(lotes, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Productos flash para filtro
    productos_flash = Producto.objects.filter(
        tipo_producto='NO_INVENTARIABLE',
        activo=True
    ).order_by('nombre')

    context = {
        'page_obj': page_obj,
        'productos_flash': productos_flash,
        'fecha_filtro': fecha or timezone.now().date().isoformat(),
    }

    return render(request, 'inventory/admin/lote_diario_lista.html', context)


@require_inventory_access
def lote_diario_crear(request):
    """Registrar nuevo lote diario de producto flash"""
    if request.method == 'POST':
        form = LoteDiarioForm(request.POST)
        if form.is_valid():
            lote = form.save(commit=False)
            lote.usuario = request.user
            lote.save()

            # Crear movimiento de adquisición
            MovimientoFlash.objects.create(
                lote=lote,
                tipo='ADQUISICION',
                cantidad=lote.cantidad_adquirida,
                usuario=request.user,
                observaciones='Registro inicial del lote'
            )

            messages.success(
                request,
                f'Lote de "{lote.producto.nombre}" registrado exitosamente. '
                f'Cantidad disponible: {lote.cantidad_adquirida} {lote.producto.unidad}'
            )
            return redirect('admin_lote_diario_lista')
    else:
        form = LoteDiarioForm(initial={'fecha': timezone.now().date()})

    context = {'form': form, 'accion': 'Registrar'}
    return render(request, 'inventory/admin/lote_diario_form.html', context)


@require_inventory_access
def lote_diario_detalle(request, pk):
    """Detalle de un lote diario con sus movimientos"""
    lote = get_object_or_404(LoteDiario, pk=pk)
    movimientos = lote.movimientos.select_related('usuario', 'pedido').all()

    context = {
        'lote': lote,
        'movimientos': movimientos,
    }

    return render(request, 'inventory/admin/lote_diario_detalle.html', context)


@require_inventory_access
def lote_diario_cerrar(request, pk):
    """Cerrar lote diario y registrar merma si hay sobrante"""
    lote = get_object_or_404(LoteDiario, pk=pk)

    if not lote.activo:
        messages.warning(request, 'Este lote ya fue cerrado anteriormente.')
        return redirect('admin_lote_diario_detalle', pk=pk)

    if request.method == 'POST':
        cantidad_sobrante = lote.cantidad_disponible

        # Cerrar el lote
        lote.cerrar_lote(usuario=request.user)

        if cantidad_sobrante > 0:
            messages.info(
                request,
                f'Lote cerrado. Se registró merma de {cantidad_sobrante} {lote.producto.unidad} '
                f'(producto no vendido).'
            )
        else:
            messages.success(request, 'Lote cerrado exitosamente. Todo el producto fue vendido.')

        return redirect('admin_lote_diario_lista')

    context = {'lote': lote}
    return render(request, 'inventory/admin/lote_diario_confirmar_cerrar.html', context)


# ========== AJUSTE DE STOCK CON MERMA OPCIONAL (Bodeguero) ==========

@require_role('ADMIN', 'BODEGUERO')
def ajustar_stock(request, pk):
    """
    Vista especial para BODEGUERO y ADMIN.
    Permite ajustar stock de un producto y registrar merma OPCIONAL en un solo paso.
    Agiliza el proceso de verificacion de inventario.
    """
    from decimal import Decimal

    producto = get_object_or_404(Producto, pk=pk)

    if request.method == 'POST':
        nuevo_stock = request.POST.get('nuevo_stock')
        registrar_merma = request.POST.get('registrar_merma') == 'on'
        cantidad_merma = request.POST.get('cantidad_merma')
        motivo_merma = request.POST.get('motivo_merma')
        observaciones = request.POST.get('observaciones', '')

        try:
            nuevo_stock = Decimal(nuevo_stock)
        except:
            messages.error(request, 'El stock ingresado no es valido.')
            return redirect('admin_producto_detalle', pk=producto.pk)

        stock_anterior = producto.stock_actual
        diferencia = nuevo_stock - stock_anterior

        # Actualizar stock del producto
        producto.stock_actual = nuevo_stock
        producto.save()

        # Crear movimiento de ajuste
        if diferencia != 0:
            tipo_mov = 'ENTRADA' if diferencia > 0 else 'AJUSTE'
            MovimientoStock.objects.create(
                producto=producto,
                tipo=tipo_mov,
                cantidad=abs(diferencia),
                stock_anterior=stock_anterior,
                stock_nuevo=nuevo_stock,
                usuario=request.user,
                observaciones=observaciones or f'Ajuste de stock por verificacion'
            )
            messages.success(
                request,
                f'Stock de "{producto.nombre}" ajustado de {stock_anterior} a {nuevo_stock} {producto.unidad}'
            )

        # Registrar merma si se indica
        if registrar_merma and cantidad_merma:
            try:
                cantidad_merma = Decimal(cantidad_merma)
                if cantidad_merma > 0:
                    merma = Merma.objects.create(
                        producto=producto,
                        cantidad=cantidad_merma,
                        motivo=motivo_merma or 'OTRO',
                        descripcion=observaciones,
                        usuario=request.user
                    )

                    # Descontar merma del stock ya actualizado
                    stock_antes_merma = producto.stock_actual
                    producto.stock_actual -= cantidad_merma
                    producto.save()

                    # Crear movimiento de merma
                    MovimientoStock.objects.create(
                        producto=producto,
                        tipo='MERMA',
                        cantidad=cantidad_merma,
                        stock_anterior=stock_antes_merma,
                        stock_nuevo=producto.stock_actual,
                        usuario=request.user,
                        observaciones=f'Merma: {merma.get_motivo_display()} - {observaciones}'
                    )

                    messages.info(
                        request,
                        f'Merma de {cantidad_merma} {producto.unidad} registrada. '
                        f'Stock final: {producto.stock_actual} {producto.unidad}'
                    )
            except:
                messages.warning(request, 'No se pudo registrar la merma. Verifique la cantidad.')

        return redirect('admin_producto_detalle', pk=producto.pk)

    context = {
        'producto': producto,
        'motivos_merma': Merma.MOTIVO_CHOICES,
    }
    return render(request, 'inventory/admin/ajustar_stock.html', context)


# ========== VERIFICACION DE STOCK (Bodeguero) ==========

@require_role('ADMIN', 'BODEGUERO')
def verificacion_pendientes(request):
    """
    Lista de movimientos de stock pendientes de verificacion.
    El bodeguero debe verificar que las cantidades ingresadas por compras
    coincidan con lo que realmente llego.
    """
    # Solo entradas pendientes de verificacion
    movimientos_pendientes = MovimientoStock.objects.filter(
        tipo='ENTRADA',
        estado_verificacion='PENDIENTE'
    ).select_related('producto', 'usuario').order_by('-fecha')

    # Filtrar por fecha si se especifica
    fecha_desde = request.GET.get('fecha_desde')
    fecha_hasta = request.GET.get('fecha_hasta')
    if fecha_desde:
        movimientos_pendientes = movimientos_pendientes.filter(fecha__date__gte=fecha_desde)
    if fecha_hasta:
        movimientos_pendientes = movimientos_pendientes.filter(fecha__date__lte=fecha_hasta)

    # Estadisticas
    total_pendientes = movimientos_pendientes.count()
    verificados_hoy = MovimientoStock.objects.filter(
        estado_verificacion='VERIFICADO',
        fecha_verificacion__date=timezone.now().date()
    ).count()

    context = {
        'movimientos': movimientos_pendientes,
        'total_pendientes': total_pendientes,
        'verificados_hoy': verificados_hoy,
    }
    return render(request, 'inventory/admin/verificacion_pendientes.html', context)


@require_role('ADMIN', 'BODEGUERO')
def verificar_movimiento(request, pk):
    """
    Verificar un movimiento de stock especifico.
    El bodeguero confirma la cantidad real y puede registrar diferencias.
    """
    from decimal import Decimal

    movimiento = get_object_or_404(MovimientoStock, pk=pk)

    if movimiento.estado_verificacion != 'PENDIENTE':
        messages.warning(request, 'Este movimiento ya fue verificado.')
        return redirect('admin_verificacion_pendientes')

    if request.method == 'POST':
        accion = request.POST.get('accion')
        cantidad_real = request.POST.get('cantidad_real')
        notas = request.POST.get('notas', '')
        registrar_merma = request.POST.get('registrar_merma') == 'on'
        cantidad_merma = request.POST.get('cantidad_merma')
        motivo_merma = request.POST.get('motivo_merma')

        try:
            cantidad_real = Decimal(cantidad_real) if cantidad_real else movimiento.cantidad
        except:
            cantidad_real = movimiento.cantidad

        if accion == 'verificar':
            # Calcular diferencia
            diferencia = cantidad_real - movimiento.cantidad

            # Actualizar movimiento
            movimiento.estado_verificacion = 'VERIFICADO'
            movimiento.verificado_por = request.user
            movimiento.fecha_verificacion = timezone.now()
            movimiento.cantidad_real = cantidad_real
            movimiento.diferencia_verificacion = diferencia
            movimiento.notas_verificacion = notas
            movimiento.save()

            # Si hay diferencia, ajustar el stock del producto
            if diferencia != 0:
                producto = movimiento.producto
                stock_anterior = producto.stock_actual
                producto.stock_actual += diferencia  # Puede ser positivo o negativo
                producto.save()

                # Crear movimiento de ajuste
                MovimientoStock.objects.create(
                    producto=producto,
                    tipo='AJUSTE',
                    cantidad=abs(diferencia),
                    stock_anterior=stock_anterior,
                    stock_nuevo=producto.stock_actual,
                    usuario=request.user,
                    estado_verificacion='VERIFICADO',
                    verificado_por=request.user,
                    fecha_verificacion=timezone.now(),
                    observaciones=f'Ajuste por verificacion. Diferencia: {diferencia}. {notas}'
                )

                messages.info(
                    request,
                    f'Diferencia de {diferencia} {producto.unidad} detectada y ajustada en stock.'
                )

            # Registrar merma si se indica
            if registrar_merma and cantidad_merma:
                try:
                    cantidad_merma = Decimal(cantidad_merma)
                    if cantidad_merma > 0:
                        producto = movimiento.producto
                        merma = Merma.objects.create(
                            producto=producto,
                            cantidad=cantidad_merma,
                            motivo=motivo_merma or 'DAÑO',
                            descripcion=f'Merma detectada en verificacion. {notas}',
                            usuario=request.user
                        )

                        # Descontar merma del stock
                        stock_anterior = producto.stock_actual
                        producto.stock_actual -= cantidad_merma
                        producto.save()

                        # Crear movimiento de merma
                        MovimientoStock.objects.create(
                            producto=producto,
                            tipo='MERMA',
                            cantidad=cantidad_merma,
                            stock_anterior=stock_anterior,
                            stock_nuevo=producto.stock_actual,
                            usuario=request.user,
                            estado_verificacion='VERIFICADO',
                            verificado_por=request.user,
                            fecha_verificacion=timezone.now(),
                            observaciones=f'Merma en verificacion: {merma.get_motivo_display()}'
                        )

                        messages.warning(
                            request,
                            f'Merma de {cantidad_merma} {producto.unidad} registrada.'
                        )
                except Exception as e:
                    messages.error(request, f'Error al registrar merma: {str(e)}')

            messages.success(request, f'Movimiento verificado correctamente.')

        elif accion == 'rechazar':
            # Rechazar el movimiento - revertir el stock
            producto = movimiento.producto
            stock_anterior = producto.stock_actual
            producto.stock_actual -= movimiento.cantidad  # Devolver el stock
            producto.save()

            movimiento.estado_verificacion = 'RECHAZADO'
            movimiento.verificado_por = request.user
            movimiento.fecha_verificacion = timezone.now()
            movimiento.notas_verificacion = notas
            movimiento.save()

            # Crear movimiento de reversion
            MovimientoStock.objects.create(
                producto=producto,
                tipo='AJUSTE',
                cantidad=movimiento.cantidad,
                stock_anterior=stock_anterior,
                stock_nuevo=producto.stock_actual,
                usuario=request.user,
                estado_verificacion='VERIFICADO',
                verificado_por=request.user,
                fecha_verificacion=timezone.now(),
                observaciones=f'Reversion por rechazo de entrada. {notas}'
            )

            messages.warning(request, f'Movimiento rechazado. Stock revertido.')

        return redirect('admin_verificacion_pendientes')

    context = {
        'movimiento': movimiento,
        'motivos_merma': Merma.MOTIVO_CHOICES,
    }
    return render(request, 'inventory/admin/verificar_movimiento.html', context)
