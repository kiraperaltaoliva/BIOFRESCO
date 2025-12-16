from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Q
from clients.models import Cliente
from clients.forms import ClienteForm
from django.core.paginator import Paginator
from users.decorators import require_sales_access


@require_sales_access
def cliente_lista(request):
    """Lista de clientes con búsqueda y filtros"""
    clientes = Cliente.objects.all()

    # Búsqueda
    query = request.GET.get('q')
    if query:
        clientes = clientes.filter(
            Q(nombre_empresa__icontains=query) |
            Q(rut__icontains=query) |
            Q(nombre_contacto__icontains=query) |
            Q(email__icontains=query)
        )

    # Filtro por tipo
    tipo = request.GET.get('tipo')
    if tipo:
        clientes = clientes.filter(tipo_cliente=tipo)

    # Filtro por estado
    activo = request.GET.get('activo')
    if activo:
        clientes = clientes.filter(activo=(activo == 'true'))

    # Paginación
    paginator = Paginator(clientes, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'tipos_cliente': Cliente.TIPO_CHOICES,
        'query': query,
    }

    return render(request, 'clients/admin/cliente_lista.html', context)


@require_sales_access
def cliente_detalle(request, pk):
    """Detalle de un cliente"""
    cliente = get_object_or_404(Cliente, pk=pk)
    pedidos = cliente.pedidos.all()[:10]

    context = {
        'cliente': cliente,
        'pedidos': pedidos,
    }

    return render(request, 'clients/admin/cliente_detalle.html', context)


@require_sales_access
def cliente_crear(request):
    """Crear nuevo cliente"""
    if request.method == 'POST':
        form = ClienteForm(request.POST)
        if form.is_valid():
            cliente = form.save()
            messages.success(request, f'Cliente "{cliente.nombre_empresa}" creado exitosamente.')
            return redirect('admin_cliente_detalle', pk=cliente.pk)
    else:
        form = ClienteForm()

    context = {'form': form, 'accion': 'Crear'}
    return render(request, 'clients/admin/cliente_form.html', context)


@require_sales_access
def cliente_editar(request, pk):
    """Editar cliente existente"""
    cliente = get_object_or_404(Cliente, pk=pk)

    if request.method == 'POST':
        form = ClienteForm(request.POST, instance=cliente)
        if form.is_valid():
            form.save()
            messages.success(request, f'Cliente "{cliente.nombre_empresa}" actualizado exitosamente.')
            return redirect('admin_cliente_detalle', pk=cliente.pk)
    else:
        form = ClienteForm(instance=cliente)

    context = {'form': form, 'cliente': cliente, 'accion': 'Editar'}
    return render(request, 'clients/admin/cliente_form.html', context)


@require_sales_access
def cliente_eliminar(request, pk):
    """Eliminar (desactivar) cliente"""
    cliente = get_object_or_404(Cliente, pk=pk)

    if request.method == 'POST':
        cliente.activo = False
        cliente.save()
        messages.success(request, f'Cliente "{cliente.nombre_empresa}" desactivado exitosamente.')
        return redirect('admin_cliente_lista')

    context = {'cliente': cliente}
    return render(request, 'clients/admin/cliente_confirmar_eliminar.html', context)
