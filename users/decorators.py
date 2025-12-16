from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required


def require_role(*allowed_roles):
    """
    Decorador que requiere que el usuario tenga uno de los roles especificados.

    ROLES DISPONIBLES:
    - ADMIN: Administrador - Control total del sistema
    - COMPRAS: Encargado de Compras - Proveedores, compras, stock entrante, productos flash
    - BODEGUERO: Bodeguero - Verificar stock, ajustar inventario, registrar mermas
    - OPERADOR: Operador de Pedidos - Crear/aprobar pedidos, gestionar clientes
    - DESPACHO: Preparador/Despacho - Preparar pedidos, asignar camiones, entregar

    Uso:
        @require_role('ADMIN', 'COMPRAS')
        def mi_vista(request):
            ...

    Los superusuarios siempre tienen acceso.
    """
    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def wrapper(request, *args, **kwargs):
            # Superusuarios siempre tienen acceso
            if request.user.is_superuser:
                return view_func(request, *args, **kwargs)

            # Verificar si el usuario tiene perfil
            if not hasattr(request.user, 'profile'):
                messages.error(request, 'Tu cuenta no tiene un perfil configurado. Contacta al administrador.')
                return redirect('staff_login')

            # Verificar si el usuario esta activo
            if not request.user.profile.activo:
                messages.error(request, 'Tu cuenta esta desactivada. Contacta al administrador.')
                return redirect('staff_login')

            # Convertir roles a mayusculas para comparacion
            roles_upper = [r.upper() for r in allowed_roles]

            # Verificar si el usuario tiene alguno de los roles permitidos
            if request.user.profile.rol in roles_upper:
                return view_func(request, *args, **kwargs)

            # Si no tiene permiso, mostrar mensaje y redirigir
            messages.error(request, 'No tienes permiso para acceder a esta seccion.')
            return redirect('staff_dashboard')

        return wrapper
    return decorator


# ========== DECORADORES POR ROL INDIVIDUAL ==========

def require_admin(view_func):
    """Decorador que requiere rol de administrador"""
    return require_role('ADMIN')(view_func)


def require_compras(view_func):
    """Decorador que requiere rol de encargado de compras o admin"""
    return require_role('ADMIN', 'COMPRAS')(view_func)


def require_bodeguero(view_func):
    """Decorador que requiere rol de bodeguero o admin"""
    return require_role('ADMIN', 'BODEGUERO')(view_func)


def require_operador(view_func):
    """Decorador que requiere rol de operador de pedidos o admin"""
    return require_role('ADMIN', 'OPERADOR')(view_func)


def require_despacho(view_func):
    """Decorador que requiere rol de despacho o admin"""
    return require_role('ADMIN', 'DESPACHO')(view_func)


# ========== DECORADORES POR AREA FUNCIONAL ==========

def require_staff(view_func):
    """
    Decorador que requiere cualquier rol de staff.
    Todos los roles del sistema tienen acceso.
    """
    return require_role('ADMIN', 'COMPRAS', 'BODEGUERO', 'OPERADOR', 'DESPACHO')(view_func)


def require_inventory_access(view_func):
    """
    Decorador para acceso a inventario.
    COMPRAS: Ver productos, registrar compras, ingresar stock
    BODEGUERO: Ver inventario, ajustar stock, registrar mermas
    OPERADOR: Ver productos y stock (para crear pedidos)
    ADMIN: Todo
    """
    return require_role('ADMIN', 'COMPRAS', 'BODEGUERO', 'OPERADOR')(view_func)


def require_compras_access(view_func):
    """
    Decorador para gestion de compras.
    Solo COMPRAS y ADMIN pueden gestionar proveedores, compras y productos flash.
    """
    return require_role('ADMIN', 'COMPRAS')(view_func)


def require_bodega_access(view_func):
    """
    Decorador para operaciones de bodega.
    Solo BODEGUERO y ADMIN pueden ajustar stock y registrar mermas.
    """
    return require_role('ADMIN', 'BODEGUERO')(view_func)


def require_pedidos_access(view_func):
    """
    Decorador para gestion de pedidos.
    OPERADOR: Crear, aprobar, cancelar pedidos
    ADMIN: Todo
    """
    return require_role('ADMIN', 'OPERADOR')(view_func)


def require_clientes_access(view_func):
    """
    Decorador para gestion de clientes.
    Solo OPERADOR y ADMIN pueden gestionar clientes.
    """
    return require_role('ADMIN', 'OPERADOR')(view_func)


def require_despacho_access(view_func):
    """
    Decorador para operaciones de despacho.
    Solo DESPACHO y ADMIN pueden preparar, asignar camiones y entregar.
    """
    return require_role('ADMIN', 'DESPACHO')(view_func)


def require_ver_pedidos(view_func):
    """
    Decorador para ver pedidos (solo lectura).
    Todos los roles pueden ver pedidos.
    """
    return require_role('ADMIN', 'COMPRAS', 'BODEGUERO', 'OPERADOR', 'DESPACHO')(view_func)


def require_reportes_access(view_func):
    """
    Decorador para ver reportes.
    Solo ADMIN y COMPRAS pueden ver reportes completos.
    """
    return require_role('ADMIN', 'COMPRAS')(view_func)


def require_usuarios_access(view_func):
    """
    Decorador para gestion de usuarios.
    Solo ADMIN puede gestionar usuarios del sistema.
    """
    return require_role('ADMIN')(view_func)


# ========== ALIASES LEGACY PARA COMPATIBILIDAD ==========
# Estos decoradores mantienen compatibilidad con el codigo existente
# que usaba los nombres antiguos de roles (VENDEDOR -> OPERADOR)

def require_vendedor(view_func):
    """
    DEPRECATED: Usar require_operador() o require_pedidos_access()
    Mantiene compatibilidad con codigo que usaba el rol VENDEDOR.
    """
    return require_role('ADMIN', 'OPERADOR')(view_func)


def require_sales_access(view_func):
    """
    DEPRECATED: Usar require_pedidos_access() o require_clientes_access()
    Decorador legacy para acceso a ventas.
    Ahora mapea a OPERADOR (antes VENDEDOR).
    """
    return require_role('ADMIN', 'OPERADOR')(view_func)
