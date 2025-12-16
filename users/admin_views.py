from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from .models import UserProfile
from .forms import UsuarioCrearForm, UsuarioEditarForm, UserProfileForm
from .decorators import require_admin


@require_admin
def usuario_lista(request):
    """Lista de usuarios STAFF del sistema (excluyendo clientes)"""
    # Solo usuarios que tienen profile (staff) - excluir clientes y superusuarios
    usuarios = User.objects.select_related('profile').filter(
        is_superuser=False,
        profile__isnull=False  # Solo usuarios con perfil de staff
    ).order_by('username')

    # Filtro por rol
    rol = request.GET.get('rol')
    if rol:
        usuarios = usuarios.filter(profile__rol=rol)

    # Filtro por estado
    estado = request.GET.get('estado')
    if estado == 'activo':
        usuarios = usuarios.filter(is_active=True, profile__activo=True)
    elif estado == 'inactivo':
        usuarios = usuarios.filter(is_active=False) | usuarios.filter(profile__activo=False)

    # Busqueda
    busqueda = request.GET.get('busqueda', '')
    if busqueda:
        from django.db.models import Q
        usuarios = usuarios.filter(
            Q(username__icontains=busqueda) |
            Q(first_name__icontains=busqueda) |
            Q(last_name__icontains=busqueda) |
            Q(email__icontains=busqueda)
        )

    # Paginacion
    paginator = Paginator(usuarios, 20)
    page = request.GET.get('page')
    usuarios = paginator.get_page(page)

    context = {
        'usuarios': usuarios,
        'roles': UserProfile.ROL_CHOICES,
        'rol_seleccionado': rol,
        'estado_seleccionado': estado,
        'busqueda': busqueda,
    }
    return render(request, 'users/admin/usuario_lista.html', context)


@require_admin
def usuario_crear(request):
    """Crear nuevo usuario"""
    if request.method == 'POST':
        form = UsuarioCrearForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f'Usuario "{user.username}" creado exitosamente.')
            return redirect('admin_usuario_lista')
    else:
        form = UsuarioCrearForm()

    return render(request, 'users/admin/usuario_form.html', {
        'form': form,
        'titulo': 'Crear Usuario',
        'es_nuevo': True
    })


@require_admin
def usuario_editar(request, pk):
    """Editar usuario staff existente"""
    usuario = get_object_or_404(User, pk=pk)

    # No permitir editar superusuarios
    if usuario.is_superuser:
        messages.error(request, 'No puedes editar un superusuario.')
        return redirect('admin_usuario_lista')

    # No permitir editar usuarios que son clientes (sin profile de staff)
    if not hasattr(usuario, 'profile') or usuario.profile is None:
        messages.error(request, 'Este usuario es un cliente. Editelo desde la seccion de Clientes.')
        return redirect('admin_usuario_lista')

    if request.method == 'POST':
        user_form = UsuarioEditarForm(request.POST, instance=usuario)
        profile_form = UserProfileForm(request.POST, instance=usuario.profile)

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, f'Usuario "{usuario.username}" actualizado.')
            return redirect('admin_usuario_lista')
    else:
        user_form = UsuarioEditarForm(instance=usuario)
        profile_form = UserProfileForm(instance=usuario.profile)

    return render(request, 'users/admin/usuario_form.html', {
        'form': user_form,
        'profile_form': profile_form,
        'usuario': usuario,
        'titulo': f'Editar Usuario: {usuario.username}',
        'es_nuevo': False
    })


@require_admin
def usuario_detalle(request, pk):
    """Ver detalle de usuario"""
    usuario = get_object_or_404(User, pk=pk)

    context = {
        'usuario': usuario,
    }
    return render(request, 'users/admin/usuario_detalle.html', context)


@require_admin
def usuario_toggle_activo(request, pk):
    """Activar/desactivar usuario"""
    usuario = get_object_or_404(User, pk=pk)

    # No permitir desactivar superusuarios
    if usuario.is_superuser:
        messages.error(request, 'No puedes desactivar un superusuario.')
        return redirect('admin_usuario_lista')

    # Toggle estado
    usuario.is_active = not usuario.is_active
    usuario.save()

    if hasattr(usuario, 'profile'):
        usuario.profile.activo = usuario.is_active
        usuario.profile.save()

    estado = 'activado' if usuario.is_active else 'desactivado'
    messages.success(request, f'Usuario "{usuario.username}" {estado}.')

    return redirect('admin_usuario_lista')
