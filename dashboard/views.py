from django.shortcuts import render
from django.db.models import Sum, Count, Q, F
from django.utils import timezone
from datetime import timedelta
from inventory.models import Producto, Alerta, Merma, MovimientoStock, LoteDiario
from orders.models import Pedido, Camion
from clients.models import Cliente
from decimal import Decimal
from users.decorators import require_staff


@require_staff
def admin_dashboard(request):
    """
    Dashboard principal - Muestra contenido segun el rol del usuario.

    ROLES:
    - ADMIN: Ve todo el sistema
    - COMPRAS: Proveedores, compras pendientes, productos flash
    - BODEGUERO: Stock, alertas, mermas, verificacion
    - OPERADOR: Pedidos nuevos, clientes, aprobaciones
    - DESPACHO: Pedidos listos, camiones, entregas del dia
    """
    user = request.user
    rol = user.profile.rol if hasattr(user, 'profile') else 'ADMIN'

    # Fecha de hoy
    hoy_inicio = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
    inicio_mes = timezone.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    # Contexto base
    context = {
        'rol': rol,
        'fecha_hoy': timezone.now(),
    }

    # ========== DATOS PARA ADMIN (todo) ==========
    if rol == 'ADMIN' or user.is_superuser:
        from inventory.models import Proveedor
        from users.models import UserProfile

        # ===== ALERTAS (PROMINENTES) =====
        # Alertas activas del sistema
        alertas_activas = Alerta.objects.filter(activa=True, vista=False).select_related('producto')
        context['alertas_activas'] = alertas_activas[:10]
        context['total_alertas'] = alertas_activas.count()

        # Productos con stock bajo (ALERTA CRITICA)
        context['productos_stock_bajo'] = Producto.objects.filter(
            stock_actual__lte=F('stock_minimo'), activo=True
        ).order_by('stock_actual')[:10]
        context['total_stock_bajo'] = Producto.objects.filter(
            stock_actual__lte=F('stock_minimo'), activo=True
        ).count()

        # Productos con stock CRITICO (menos del 50% del minimo)
        context['productos_stock_critico'] = Producto.objects.filter(
            stock_actual__lte=F('stock_minimo') * Decimal('0.5'),
            stock_actual__gt=0, activo=True
        ).order_by('stock_actual')[:5]
        context['total_stock_critico'] = Producto.objects.filter(
            stock_actual__lte=F('stock_minimo') * Decimal('0.5'),
            stock_actual__gt=0, activo=True
        ).count()

        # Productos SIN STOCK
        context['productos_sin_stock'] = Producto.objects.filter(
            stock_actual=0, activo=True, tipo_producto='INVENTARIABLE'
        ).order_by('nombre')[:10]
        context['total_sin_stock'] = Producto.objects.filter(
            stock_actual=0, activo=True, tipo_producto='INVENTARIABLE'
        ).count()

        # Productos proximos a vencer (5 dias)
        context['productos_por_vencer'] = Producto.objects.filter(
            fecha_vencimiento__lte=timezone.now().date() + timedelta(days=5),
            fecha_vencimiento__gte=timezone.now().date(),
            activo=True
        ).order_by('fecha_vencimiento')[:10]
        context['total_por_vencer'] = Producto.objects.filter(
            fecha_vencimiento__lte=timezone.now().date() + timedelta(days=5),
            fecha_vencimiento__gte=timezone.now().date(),
            activo=True
        ).count()

        # Productos VENCIDOS
        context['productos_vencidos'] = Producto.objects.filter(
            fecha_vencimiento__lt=timezone.now().date(),
            activo=True
        ).order_by('fecha_vencimiento')[:5]
        context['total_vencidos'] = Producto.objects.filter(
            fecha_vencimiento__lt=timezone.now().date(),
            activo=True
        ).count()

        # Productos flash sin lote hoy
        productos_flash = Producto.objects.filter(
            tipo_producto='NO_INVENTARIABLE', activo=True
        )
        lotes_hoy_productos = LoteDiario.objects.filter(
            fecha=timezone.now().date()
        ).values_list('producto_id', flat=True)
        context['productos_sin_lote'] = productos_flash.exclude(id__in=lotes_hoy_productos)
        context['total_sin_lote'] = context['productos_sin_lote'].count()

        # ===== ESTADISTICAS GENERALES =====
        context['total_productos'] = Producto.objects.filter(activo=True).count()
        context['total_productos_inventariables'] = Producto.objects.filter(
            activo=True, tipo_producto='INVENTARIABLE'
        ).count()
        context['total_productos_flash'] = Producto.objects.filter(
            activo=True, tipo_producto='NO_INVENTARIABLE'
        ).count()
        context['total_clientes'] = Cliente.objects.filter(activo=True).count()
        context['total_proveedores'] = Proveedor.objects.filter(activo=True).count()

        # Usuarios staff por rol
        context['total_staff'] = UserProfile.objects.count()
        context['staff_por_rol'] = {
            'admin': UserProfile.objects.filter(rol='ADMIN').count(),
            'compras': UserProfile.objects.filter(rol='COMPRAS').count(),
            'bodeguero': UserProfile.objects.filter(rol='BODEGUERO').count(),
            'operador': UserProfile.objects.filter(rol='OPERADOR').count(),
            'despacho': UserProfile.objects.filter(rol='DESPACHO').count(),
        }

        # ===== PEDIDOS POR ESTADO =====
        context['pedidos_recibidos'] = Pedido.objects.filter(estado='RECIBIDO').count()
        context['pedidos_aprobados'] = Pedido.objects.filter(estado='APROBADO').count()
        context['pedidos_preparacion'] = Pedido.objects.filter(estado='EN_PREPARACION').count()
        context['pedidos_listos'] = Pedido.objects.filter(estado='LISTO').count()
        context['pedidos_en_despacho'] = Pedido.objects.filter(estado='EN_DESPACHO').count()
        context['pedidos_entregados_hoy'] = Pedido.objects.filter(
            estado='ENTREGADO', fecha_entrega_real__gte=hoy_inicio
        ).count()
        context['pedidos_cancelados_hoy'] = Pedido.objects.filter(
            estado='CANCELADO', fecha_pedido__gte=hoy_inicio
        ).count()

        # Total pedidos activos (no entregados ni cancelados)
        context['pedidos_activos_total'] = (
            context['pedidos_recibidos'] + context['pedidos_aprobados'] +
            context['pedidos_preparacion'] + context['pedidos_listos'] +
            context['pedidos_en_despacho']
        )

        # ===== ESTADISTICAS DEL DIA =====
        context['pedidos_hoy'] = Pedido.objects.filter(fecha_pedido__gte=hoy_inicio).count()
        context['ventas_hoy'] = Pedido.objects.filter(
            fecha_pedido__gte=hoy_inicio
        ).exclude(estado='CANCELADO').aggregate(total=Sum('total'))['total'] or Decimal('0')

        # ===== ESTADISTICAS DEL MES =====
        context['pedidos_mes'] = Pedido.objects.filter(fecha_pedido__gte=inicio_mes).count()
        context['ventas_mes'] = Pedido.objects.filter(
            fecha_pedido__gte=inicio_mes
        ).exclude(estado='CANCELADO').aggregate(total=Sum('total'))['total'] or Decimal('0')

        # Mermas del mes
        mermas_mes = Merma.objects.filter(fecha__gte=inicio_mes)
        context['total_mermas_mes'] = mermas_mes.aggregate(
            total=Sum('costo_perdida'))['total'] or Decimal('0')
        context['cantidad_mermas_mes'] = mermas_mes.count()

        # ===== LOTES FLASH DEL DIA =====
        lotes_del_dia = LoteDiario.objects.filter(fecha=timezone.now().date())
        context['lotes_hoy'] = lotes_del_dia.select_related('producto')
        context['lotes_hoy_count'] = lotes_del_dia.count()
        context['lotes_vendidos_hoy'] = lotes_del_dia.aggregate(
            total=Sum('cantidad_vendida'))['total'] or Decimal('0')

        # ===== MOVIMIENTOS RECIENTES =====
        context['movimientos_hoy'] = MovimientoStock.objects.filter(
            fecha__gte=hoy_inicio
        ).count()
        context['entradas_hoy'] = MovimientoStock.objects.filter(
            fecha__gte=hoy_inicio, tipo='ENTRADA'
        ).count()
        context['salidas_hoy'] = MovimientoStock.objects.filter(
            fecha__gte=hoy_inicio, tipo='SALIDA'
        ).count()

        # ===== PEDIDOS RECIENTES =====
        context['pedidos_recientes'] = Pedido.objects.select_related(
            'cliente').order_by('-fecha_pedido')[:10]

        # ===== CAMIONES =====
        context['camiones_disponibles_count'] = Camion.objects.filter(
            activo=True, estado='DISPONIBLE').count()
        context['camiones_en_ruta_count'] = Camion.objects.filter(
            activo=True, estado='EN_RUTA').count()

    # ========== DATOS PARA COMPRAS ==========
    if rol in ['ADMIN', 'COMPRAS'] or user.is_superuser:
        from inventory.models import Proveedor

        # ===== RESUMEN DE COMPRAS/ENTRADAS DEL DIA =====
        entradas_hoy = MovimientoStock.objects.filter(
            tipo='ENTRADA', fecha__gte=hoy_inicio
        )
        context['entradas_hoy_count'] = entradas_hoy.count()
        context['entradas_hoy_cantidad'] = entradas_hoy.aggregate(
            total=Sum('cantidad'))['total'] or Decimal('0')

        # Entradas por estado de verificacion
        context['entradas_pendientes_count'] = entradas_hoy.filter(
            estado_verificacion='PENDIENTE').count()
        context['entradas_verificadas_count'] = entradas_hoy.filter(
            estado_verificacion='VERIFICADO').count()
        context['entradas_rechazadas_count'] = entradas_hoy.filter(
            estado_verificacion='RECHAZADO').count()

        # Entradas de hoy detalladas
        context['entradas_hoy_lista'] = entradas_hoy.select_related(
            'producto', 'usuario', 'proveedor'
        ).order_by('-fecha')[:15]

        # Entradas de la semana
        inicio_semana = hoy_inicio - timedelta(days=7)
        entradas_semana = MovimientoStock.objects.filter(
            tipo='ENTRADA', fecha__gte=inicio_semana
        )
        context['entradas_semana_count'] = entradas_semana.count()
        context['entradas_semana_cantidad'] = entradas_semana.aggregate(
            total=Sum('cantidad'))['total'] or Decimal('0')

        # ===== PROVEEDORES =====
        context['proveedores'] = Proveedor.objects.filter(activo=True).order_by('nombre')
        context['total_proveedores'] = Proveedor.objects.filter(activo=True).count()

        # Proveedores con compras recientes (ultimos 7 dias)
        proveedores_con_compras = MovimientoStock.objects.filter(
            tipo='ENTRADA',
            fecha__gte=inicio_semana,
            proveedor__isnull=False
        ).values('proveedor__id', 'proveedor__nombre').annotate(
            total_entradas=Count('id'),
            cantidad_total=Sum('cantidad')
        ).order_by('-total_entradas')[:5]
        context['proveedores_activos_semana'] = proveedores_con_compras

        # ===== ALERTAS DE STOCK (necesitan reposicion) =====
        context['alertas_stock_bajo'] = Alerta.objects.filter(
            activa=True, tipo='STOCK_BAJO'
        ).select_related('producto').order_by('-fecha_creacion')[:10]
        context['alertas_stock_bajo_count'] = Alerta.objects.filter(
            activa=True, tipo='STOCK_BAJO').count()

        # Productos con stock bajo (necesitan reposicion)
        context['productos_stock_critico'] = Producto.objects.filter(
            stock_actual__lte=F('stock_minimo'), activo=True,
            tipo_producto='INVENTARIABLE'
        ).select_related('proveedor').order_by('stock_actual')[:10]
        context['total_productos_stock_bajo'] = Producto.objects.filter(
            stock_actual__lte=F('stock_minimo'), activo=True,
            tipo_producto='INVENTARIABLE'
        ).count()

        # Productos SIN STOCK (urgente)
        context['productos_sin_stock_compras'] = Producto.objects.filter(
            stock_actual=0, activo=True, tipo_producto='INVENTARIABLE'
        ).select_related('proveedor').order_by('nombre')[:10]
        context['total_sin_stock_compras'] = Producto.objects.filter(
            stock_actual=0, activo=True, tipo_producto='INVENTARIABLE'
        ).count()

        # ===== LOTES FLASH =====
        context['lotes_hoy'] = LoteDiario.objects.filter(
            fecha=timezone.now().date(), activo=True
        ).select_related('producto')

        lotes_del_dia = LoteDiario.objects.filter(fecha=timezone.now().date())
        context['lotes_hoy_count'] = lotes_del_dia.count()
        context['lotes_vendidos_hoy'] = lotes_del_dia.aggregate(
            total=Sum('cantidad_vendida'))['total'] or Decimal('0')
        context['lotes_merma_hoy'] = lotes_del_dia.aggregate(
            total=Sum('cantidad_merma'))['total'] or Decimal('0')

        # Productos flash sin lote hoy
        productos_flash = Producto.objects.filter(
            tipo_producto='NO_INVENTARIABLE', activo=True
        )
        lotes_hoy_productos = LoteDiario.objects.filter(
            fecha=timezone.now().date()
        ).values_list('producto_id', flat=True)
        context['productos_sin_lote'] = productos_flash.exclude(
            id__in=lotes_hoy_productos)
        context['total_sin_lote_compras'] = context['productos_sin_lote'].count()

        # ===== PEDIDOS (para planificar compras) =====
        context['pedidos_dia_count'] = Pedido.objects.filter(
            fecha_pedido__gte=hoy_inicio
        ).count()
        context['pedidos_dia_valor'] = Pedido.objects.filter(
            fecha_pedido__gte=hoy_inicio
        ).aggregate(total=Sum('total'))['total'] or Decimal('0')

        context['resumen_pedidos'] = {
            'recibidos': Pedido.objects.filter(estado='RECIBIDO').count(),
            'aprobados': Pedido.objects.filter(estado='APROBADO').count(),
            'preparacion': Pedido.objects.filter(estado='EN_PREPARACION').count(),
            'listos': Pedido.objects.filter(estado='LISTO').count(),
        }

        # Compras recientes (todas)
        context['compras_recientes'] = MovimientoStock.objects.filter(
            tipo='ENTRADA'
        ).select_related('producto', 'usuario', 'proveedor').order_by('-fecha')[:10]

    # ========== DATOS PARA BODEGUERO ==========
    if rol in ['ADMIN', 'BODEGUERO'] or user.is_superuser:
        # Alertas de stock
        alertas_stock = Alerta.objects.filter(
            activa=True, vista=False, tipo='STOCK_BAJO'
        ).select_related('producto')[:5]
        context['alertas_stock'] = alertas_stock
        context['alertas_stock_count'] = alertas_stock.count()

        # Productos con stock bajo
        context['productos_stock_bajo'] = Producto.objects.filter(
            stock_actual__lte=F('stock_minimo'), activo=True
        ).order_by('stock_actual')[:5]

        # Productos por vencer
        context['productos_por_vencer'] = Producto.objects.filter(
            fecha_vencimiento__lte=timezone.now().date() + timedelta(days=5),
            fecha_vencimiento__gte=timezone.now().date(),
            activo=True
        ).order_by('fecha_vencimiento')[:5]

        # Mermas recientes
        context['mermas_recientes'] = Merma.objects.select_related(
            'producto').order_by('-fecha')[:5]

        # Movimientos de hoy (lista para bodeguero)
        context['movimientos_recientes_bodega'] = MovimientoStock.objects.filter(
            fecha__gte=hoy_inicio
        ).select_related('producto').order_by('-fecha')[:5]

        # Pedidos para ver (solo lectura)
        context['pedidos_en_preparacion'] = Pedido.objects.filter(
            estado__in=['EN_PREPARACION', 'LISTO']
        ).select_related('cliente').order_by('-fecha_pedido')[:5]

        # NUEVO: Lotes flash pendientes de verificar (compras sin confirmar)
        # Lotes creados hoy que el bodeguero debe verificar
        context['lotes_pendientes_verificar'] = LoteDiario.objects.filter(
            fecha=timezone.now().date(),
            activo=True
        ).select_related('producto', 'usuario').order_by('-fecha_creacion')

        # NUEVO: Entradas PENDIENTES de verificacion (IMPORTANTE para bodeguero)
        context['entradas_pendientes'] = MovimientoStock.objects.filter(
            tipo='ENTRADA',
            estado_verificacion='PENDIENTE'
        ).select_related('producto', 'usuario').order_by('-fecha')[:10]
        context['total_pendientes_verificar'] = MovimientoStock.objects.filter(
            tipo='ENTRADA',
            estado_verificacion='PENDIENTE'
        ).count()

        # Movimientos de entrada recientes (stock ingresado por compras)
        context['entradas_recientes'] = MovimientoStock.objects.filter(
            tipo='ENTRADA',
            fecha__gte=hoy_inicio - timedelta(days=3)
        ).select_related('producto', 'usuario').order_by('-fecha')[:10]

        # Verificados hoy
        context['verificados_hoy'] = MovimientoStock.objects.filter(
            estado_verificacion='VERIFICADO',
            fecha_verificacion__gte=hoy_inicio
        ).count()

    # ========== DATOS PARA OPERADOR ==========
    if rol in ['ADMIN', 'OPERADOR'] or user.is_superuser:
        # Pedidos por aprobar
        context['pedidos_por_aprobar'] = Pedido.objects.filter(
            estado='RECIBIDO'
        ).select_related('cliente').order_by('-fecha_pedido')[:10]
        context['pedidos_recibidos_count'] = Pedido.objects.filter(
            estado='RECIBIDO').count()

        # Pedidos del dia
        context['pedidos_hoy'] = Pedido.objects.filter(
            fecha_pedido__gte=hoy_inicio
        ).count()

        # Clientes recientes
        context['clientes_recientes'] = Cliente.objects.filter(
            activo=True).order_by('-fecha_registro')[:5]

        # Total clientes activos
        context['total_clientes'] = Cliente.objects.filter(activo=True).count()

        # NUEVO: Stock disponible para verificar antes de aprobar pedidos
        context['productos_con_stock'] = Producto.objects.filter(
            activo=True,
            tipo_producto='INVENTARIABLE',
            stock_actual__gt=0
        ).order_by('nombre')[:20]

        # NUEVO: Productos flash disponibles hoy (con lote activo)
        lotes_activos_hoy = LoteDiario.objects.filter(
            fecha=timezone.now().date(),
            activo=True
        ).select_related('producto')
        context['productos_flash_disponibles'] = lotes_activos_hoy

        # NUEVO: Resumen rapido de stock
        context['resumen_stock'] = {
            'total_productos': Producto.objects.filter(activo=True).count(),
            'con_stock': Producto.objects.filter(activo=True, stock_actual__gt=0).count(),
            'sin_stock': Producto.objects.filter(activo=True, stock_actual=0).count(),
            'stock_bajo': Producto.objects.filter(
                activo=True, stock_actual__lte=F('stock_minimo'), stock_actual__gt=0
            ).count(),
        }

    # ========== DATOS PARA DESPACHO ==========
    if rol in ['ADMIN', 'DESPACHO'] or user.is_superuser:
        # Pedidos para preparar (aprobados)
        context['pedidos_para_preparar'] = Pedido.objects.filter(
            estado='APROBADO'
        ).select_related('cliente').order_by('fecha_pedido')[:10]
        context['pedidos_aprobados_count'] = Pedido.objects.filter(
            estado='APROBADO').count()

        # Pedidos en preparacion
        context['pedidos_preparando'] = Pedido.objects.filter(
            estado='EN_PREPARACION'
        ).select_related('cliente').order_by('fecha_pedido')[:10]
        context['pedidos_preparacion_count'] = Pedido.objects.filter(
            estado='EN_PREPARACION').count()

        # Pedidos listos para despacho
        context['pedidos_listos_despacho'] = Pedido.objects.filter(
            estado='LISTO'
        ).select_related('cliente').order_by('fecha_pedido')[:10]
        context['pedidos_listos_count'] = Pedido.objects.filter(
            estado='LISTO').count()

        # Pedidos en despacho
        context['pedidos_en_ruta'] = Pedido.objects.filter(
            estado='EN_DESPACHO'
        ).select_related('cliente', 'camion').order_by('orden_entrega')[:10]
        context['pedidos_en_despacho_count'] = Pedido.objects.filter(
            estado='EN_DESPACHO').count()

        # Camiones disponibles
        context['camiones_disponibles'] = Camion.objects.filter(
            activo=True, estado='DISPONIBLE')
        context['camiones_en_ruta'] = Camion.objects.filter(
            activo=True, estado='EN_RUTA')

    return render(request, 'dashboard/admin_dashboard.html', context)
