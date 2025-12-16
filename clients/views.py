from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.db.models import Q
from inventory.models import Producto
from clients.models import CarritoItem, Cliente
from orders.models import Pedido, DetallePedido
from clients.forms import RegistroForm, ClienteRegistroForm


def cliente_login(request):
    """Login para clientes usando email"""
    # Si ya esta autenticado como cliente, redirigir a tienda
    if request.user.is_authenticated:
        # Si es staff, cerrar sesion para que inicie como cliente
        if hasattr(request.user, 'profile'):
            logout(request)
        else:
            return redirect('tienda')

    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')

        # Autenticar usando email como username
        user = authenticate(request, username=email, password=password)

        if user is not None:
            # Verificar que sea un cliente (no staff)
            if hasattr(user, 'profile'):
                messages.error(request, 'Esta cuenta es de staff. Use el acceso de staff.')
                return render(request, 'clients/login.html')

            # Verificar que tenga cliente asociado
            if not hasattr(user, 'cliente'):
                messages.error(request, 'No se encontro perfil de cliente para esta cuenta.')
                return render(request, 'clients/login.html')

            # Verificar que el cliente este activo
            if not user.cliente.activo:
                messages.error(request, 'Tu cuenta esta desactivada. Contacta al administrador.')
                return render(request, 'clients/login.html')

            login(request, user)
            messages.success(request, f'Bienvenido {user.cliente.nombre_contacto}')
            return redirect('tienda')
        else:
            messages.error(request, 'Email o contrasena incorrectos.')

    return render(request, 'clients/login.html')


def cliente_registro(request):
    """Registro de nuevos clientes"""
    if request.user.is_authenticated:
        return redirect('tienda')

    if request.method == 'POST':
        form = ClienteRegistroForm(request.POST)
        if form.is_valid():
            user, cliente = form.save()
            login(request, user)
            messages.success(request, f'Bienvenido a Biofresco, {cliente.nombre_contacto}!')
            return redirect('tienda')
    else:
        form = ClienteRegistroForm()

    return render(request, 'clients/registro.html', {'form': form})


def cliente_logout(request):
    """Cerrar sesion de cliente"""
    logout(request)
    messages.info(request, 'Has cerrado sesion. Vuelve pronto!')
    return redirect('cliente_login')


def registro(request):
    """Registro de nuevos usuarios - Vista antigua para compatibilidad"""
    if request.user.is_authenticated:
        return redirect('tienda')

    if request.method == 'POST':
        form = RegistroForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registro exitoso! Bienvenido a Biofresco.')
            return redirect('tienda')
    else:
        form = RegistroForm()

    return render(request, 'registration/registro.html', {'form': form})


@login_required
def tienda(request):
    """Página principal de la tienda para clientes - Tema verano"""
    # Filtrar productos activos con stock
    productos = Producto.objects.filter(activo=True, stock_actual__gt=0)

    # Productos de temporada verano
    productos_verano = productos.filter(temporada='VERANO').order_by('nombre')

    # Todos los productos disponibles
    todos_productos = productos.order_by('nombre')

    # Búsqueda
    query = request.GET.get('q')
    if query:
        todos_productos = todos_productos.filter(
            Q(nombre__icontains=query) | Q(descripcion__icontains=query)
        )

    # Contar items en el carrito
    items_carrito = 0
    if request.user.is_authenticated:
        items_carrito = CarritoItem.objects.filter(usuario=request.user).count()

    context = {
        'productos_verano': productos_verano[:8],  # Mostrar 8 productos de verano
        'todos_productos': todos_productos,
        'items_carrito': items_carrito,
        'query': query,
    }

    return render(request, 'clients/tienda.html', context)


@login_required
def agregar_al_carrito(request, producto_id):
    """Agregar producto al carrito"""
    if request.method == 'POST':
        producto = get_object_or_404(Producto, id=producto_id, activo=True)
        cantidad = float(request.POST.get('cantidad', 1))

        # Verificar stock disponible
        if cantidad > producto.stock_actual:
            messages.error(request, f'No hay suficiente stock de {producto.nombre}')
            return redirect('tienda')

        # Crear o actualizar item del carrito
        carrito_item, created = CarritoItem.objects.get_or_create(
            usuario=request.user,
            producto=producto,
            defaults={'cantidad': cantidad}
        )

        if not created:
            carrito_item.cantidad += cantidad
            # Verificar que no exceda el stock
            if carrito_item.cantidad > producto.stock_actual:
                messages.error(request, f'No hay suficiente stock de {producto.nombre}')
                return redirect('tienda')
            carrito_item.save()

        messages.success(request, f'{producto.nombre} agregado al carrito')

    return redirect('tienda')


@login_required
def ver_carrito(request):
    """Ver carrito de compras"""
    items = CarritoItem.objects.filter(usuario=request.user).select_related('producto')

    total = sum(item.subtotal for item in items)

    context = {
        'items': items,
        'total': total,
    }

    return render(request, 'clients/carrito.html', context)


@login_required
def eliminar_del_carrito(request, item_id):
    """Eliminar item del carrito"""
    item = get_object_or_404(CarritoItem, id=item_id, usuario=request.user)
    item.delete()
    messages.success(request, 'Producto eliminado del carrito')
    return redirect('ver_carrito')


@login_required
def actualizar_carrito(request, item_id):
    """Actualizar cantidad de un item del carrito"""
    if request.method == 'POST':
        item = get_object_or_404(CarritoItem, id=item_id, usuario=request.user)
        cantidad = float(request.POST.get('cantidad', 1))

        if cantidad <= 0:
            item.delete()
        elif cantidad > item.producto.stock_actual:
            messages.error(request, f'No hay suficiente stock de {item.producto.nombre}')
        else:
            item.cantidad = cantidad
            item.save()
            messages.success(request, 'Carrito actualizado')

    return redirect('ver_carrito')


@login_required
def finalizar_compra(request):
    """Finalizar compra y crear pedido"""
    items = CarritoItem.objects.filter(usuario=request.user).select_related('producto')

    if not items.exists():
        messages.error(request, 'El carrito está vacío')
        return redirect('tienda')

    # Verificar que el usuario tenga un cliente asociado
    if not hasattr(request.user, 'cliente'):
        messages.error(request, 'Debe tener un perfil de cliente para realizar compras')
        return redirect('tienda')

    # Verificar stock de todos los productos
    for item in items:
        if item.cantidad > item.producto.stock_actual:
            messages.error(
                request,
                f'No hay suficiente stock de {item.producto.nombre}. Stock disponible: {item.producto.stock_actual}'
            )
            return redirect('ver_carrito')

    # Crear pedido con estado RECIBIDO (pendiente de aprobacion por operador)
    pedido = Pedido.objects.create(
        cliente=request.user.cliente,
        usuario=request.user,
        estado='RECIBIDO'
    )

    # Crear detalles del pedido
    for item in items:
        DetallePedido.objects.create(
            pedido=pedido,
            producto=item.producto,
            cantidad=item.cantidad,
            precio_unitario=item.producto.precio
        )

    # Calcular totales
    pedido.calcular_totales()

    # Vaciar carrito - el pedido queda RECIBIDO para que el operador lo apruebe
    items.delete()
    messages.success(
        request,
        f'¡Pedido {pedido.numero_pedido} recibido exitosamente! Sera procesado por nuestro equipo.'
    )
    return redirect('mis_pedidos')


@login_required
def mis_pedidos(request):
    """Ver mis pedidos"""
    if hasattr(request.user, 'cliente'):
        pedidos = Pedido.objects.filter(
            cliente=request.user.cliente
        ).order_by('-fecha_pedido')
    else:
        pedidos = Pedido.objects.none()

    context = {
        'pedidos': pedidos,
    }

    return render(request, 'clients/mis_pedidos.html', context)
