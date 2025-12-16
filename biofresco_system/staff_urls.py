"""URLs para el panel de Staff (Admin, Bodeguero, Vendedor)"""
from django.urls import path
from users.views import staff_login, staff_logout
from dashboard.views import admin_dashboard
from inventory import admin_views as inventory_admin
from clients import admin_views as clients_admin
from orders import admin_views as orders_admin
from orders import admin_crear_pedido_views as crear_pedido
from users import admin_views as users_admin

urlpatterns = [
    # Autenticacion Staff
    path('login/', staff_login, name='staff_login'),
    path('logout/', staff_logout, name='staff_logout'),

    # Dashboard principal
    path('dashboard/', admin_dashboard, name='staff_dashboard'),

    # Usuarios (solo admin)
    path('usuarios/', users_admin.usuario_lista, name='admin_usuario_lista'),
    path('usuarios/crear/', users_admin.usuario_crear, name='admin_usuario_crear'),
    path('usuarios/<int:pk>/editar/', users_admin.usuario_editar, name='admin_usuario_editar'),
    path('usuarios/<int:pk>/toggle-activo/', users_admin.usuario_toggle_activo, name='admin_usuario_toggle_activo'),

    # Productos
    path('productos/', inventory_admin.producto_lista, name='admin_producto_lista'),
    path('productos/<int:pk>/', inventory_admin.producto_detalle, name='admin_producto_detalle'),
    path('productos/crear/', inventory_admin.producto_crear, name='admin_producto_crear'),
    path('productos/<int:pk>/editar/', inventory_admin.producto_editar, name='admin_producto_editar'),
    path('productos/<int:pk>/eliminar/', inventory_admin.producto_eliminar, name='admin_producto_eliminar'),
    path('productos/<int:pk>/ajustar-stock/', inventory_admin.ajustar_stock, name='admin_ajustar_stock'),

    # Categorias
    path('categorias/', inventory_admin.categoria_lista, name='admin_categoria_lista'),
    path('categorias/crear/', inventory_admin.categoria_crear, name='admin_categoria_crear'),
    path('categorias/<int:pk>/editar/', inventory_admin.categoria_editar, name='admin_categoria_editar'),

    # Proveedores
    path('proveedores/', inventory_admin.proveedor_lista, name='admin_proveedor_lista'),
    path('proveedores/crear/', inventory_admin.proveedor_crear, name='admin_proveedor_crear'),
    path('proveedores/<int:pk>/editar/', inventory_admin.proveedor_editar, name='admin_proveedor_editar'),

    # Movimientos de Stock
    path('movimientos/', inventory_admin.movimiento_lista, name='admin_movimiento_lista'),
    path('movimientos/crear/', inventory_admin.movimiento_crear, name='admin_movimiento_crear'),

    # Verificacion de Stock (Bodeguero)
    path('verificacion/', inventory_admin.verificacion_pendientes, name='admin_verificacion_pendientes'),
    path('verificacion/<int:pk>/', inventory_admin.verificar_movimiento, name='admin_verificar_movimiento'),

    # Mermas
    path('mermas/', inventory_admin.merma_lista, name='admin_merma_lista'),
    path('mermas/crear/', inventory_admin.merma_crear, name='admin_merma_crear'),
    path('mermas/<int:pk>/editar/', inventory_admin.merma_editar, name='admin_merma_editar'),
    path('mermas/<int:pk>/eliminar/', inventory_admin.merma_eliminar, name='admin_merma_eliminar'),

    # Lotes Diarios (Productos Flash)
    path('lotes-diarios/', inventory_admin.lote_diario_lista, name='admin_lote_diario_lista'),
    path('lotes-diarios/crear/', inventory_admin.lote_diario_crear, name='admin_lote_diario_crear'),
    path('lotes-diarios/<int:pk>/', inventory_admin.lote_diario_detalle, name='admin_lote_diario_detalle'),
    path('lotes-diarios/<int:pk>/cerrar/', inventory_admin.lote_diario_cerrar, name='admin_lote_diario_cerrar'),

    # Clientes
    path('clientes/', clients_admin.cliente_lista, name='admin_cliente_lista'),
    path('clientes/<int:pk>/', clients_admin.cliente_detalle, name='admin_cliente_detalle'),
    path('clientes/crear/', clients_admin.cliente_crear, name='admin_cliente_crear'),
    path('clientes/<int:pk>/editar/', clients_admin.cliente_editar, name='admin_cliente_editar'),
    path('clientes/<int:pk>/eliminar/', clients_admin.cliente_eliminar, name='admin_cliente_eliminar'),

    # Pedidos
    path('pedidos/', orders_admin.pedido_lista, name='admin_pedido_lista'),
    path('pedidos/<int:pk>/', orders_admin.pedido_detalle, name='admin_pedido_detalle'),
    path('pedidos/<int:pk>/cambiar-estado/', orders_admin.pedido_cambiar_estado, name='admin_pedido_cambiar_estado'),
    path('pedidos/<int:pk>/confirmar/', orders_admin.pedido_confirmar, name='admin_pedido_confirmar'),
    path('pedidos/<int:pk>/cancelar/', orders_admin.pedido_cancelar, name='admin_pedido_cancelar'),

    # Crear Pedido (Wizard de 3 pasos)
    path('pedidos/crear/paso1/', crear_pedido.pedido_crear_paso1, name='admin_pedido_crear_paso1'),
    path('pedidos/crear/paso2/', crear_pedido.pedido_crear_paso2, name='admin_pedido_crear_paso2'),
    path('pedidos/crear/paso3/', crear_pedido.pedido_crear_paso3, name='admin_pedido_crear_paso3'),
    path('pedidos/crear/cancelar-creacion/', crear_pedido.pedido_cancelar_creacion, name='admin_pedido_cancelar_creacion'),

    # Camiones (solo admin)
    path('camiones/', orders_admin.camion_lista, name='admin_camion_lista'),
    path('camiones/crear/', orders_admin.camion_crear, name='admin_camion_crear'),
    path('camiones/<int:pk>/editar/', orders_admin.camion_editar, name='admin_camion_editar'),
    path('camiones/<int:pk>/cambiar-estado/', orders_admin.camion_cambiar_estado, name='admin_camion_cambiar_estado'),
    path('camiones/<int:pk>/toggle-activo/', orders_admin.camion_toggle_activo, name='admin_camion_toggle_activo'),
]
