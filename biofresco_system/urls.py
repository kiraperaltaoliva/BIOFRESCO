"""
URL configuration for biofresco_system project.

Estructura de URLs:
- / -> Login cliente (pagina principal)
- /registro/ -> Registro de clientes
- /tienda/ -> Tienda para clientes (requiere login cliente)
- /staff/ -> Panel administrativo (requiere login staff)
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from clients.views import cliente_login, cliente_registro, cliente_logout

urlpatterns = [
    # Django Admin (mantener para superusuarios)
    path('admin/', admin.site.urls),

    # ===========================================
    # CLIENTE - Pagina publica y tienda
    # ===========================================
    # Login cliente como pagina principal
    path('', cliente_login, name='cliente_login'),
    path('registro/', cliente_registro, name='cliente_registro'),
    path('logout/', cliente_logout, name='cliente_logout'),

    # Tienda para clientes autenticados
    path('tienda/', include('clients.tienda_urls')),

    # ===========================================
    # STAFF - Panel administrativo
    # ===========================================
    path('staff/', include('biofresco_system.staff_urls')),
]

# Servir archivos media en desarrollo
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
