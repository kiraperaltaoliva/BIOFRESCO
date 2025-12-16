from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages


def staff_login(request):
    """Login para usuarios staff (admin, bodeguero, vendedor)"""
    # Si ya esta autenticado y es staff, redirigir al dashboard
    if request.user.is_authenticated:
        if hasattr(request.user, 'profile') or request.user.is_superuser:
            return redirect('staff_dashboard')
        else:
            # Es un cliente, no staff
            logout(request)

    error = None

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            # Verificar que sea un usuario staff (tiene perfil o es superuser)
            if hasattr(user, 'profile') or user.is_superuser:
                # Verificar si el perfil esta activo
                if hasattr(user, 'profile') and not user.profile.activo:
                    error = 'Tu cuenta esta desactivada. Contacta al administrador.'
                else:
                    login(request, user)
                    messages.success(request, f'Bienvenido {user.get_full_name() or user.username}')
                    return redirect('staff_dashboard')
            else:
                error = 'Esta cuenta no tiene acceso al panel de administracion.'
        else:
            error = 'Usuario o contrasena incorrectos.'

    return render(request, 'staff/login.html', {'error': error})


def staff_logout(request):
    """Cerrar sesion de staff"""
    logout(request)
    messages.info(request, 'Has cerrado sesion exitosamente.')
    return redirect('staff_login')
