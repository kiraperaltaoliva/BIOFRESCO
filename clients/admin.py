from django.contrib import admin
from .models import TipoCliente, Cliente, CarritoItem


@admin.register(TipoCliente)
class TipoClienteAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'descripcion']
    search_fields = ['nombre']


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = [
        'nombre_empresa', 'rut', 'tipo_cliente', 'nombre_contacto',
        'telefono', 'ciudad', 'activo', 'permite_entregas_flash'
    ]
    list_filter = ['tipo_cliente', 'activo', 'permite_entregas_flash', 'ciudad']
    search_fields = ['nombre_empresa', 'rut', 'nombre_contacto', 'email']
    readonly_fields = ['fecha_registro', 'fecha_actualizacion']

    fieldsets = (
        ('Información de la Empresa', {
            'fields': ('nombre_empresa', 'rut', 'tipo_cliente', 'activo')
        }),
        ('Contacto', {
            'fields': ('nombre_contacto', 'telefono', 'email')
        }),
        ('Dirección', {
            'fields': ('direccion', 'ciudad', 'region')
        }),
        ('Configuración Especial', {
            'fields': ('requerimientos_especiales', 'formato_caja', 'formato_etiqueta')
        }),
        ('Configuración Comercial', {
            'fields': ('permite_entregas_flash', 'frecuencia_pedidos')
        }),
        ('Usuario del Sistema', {
            'fields': ('usuario',),
            'classes': ('collapse',)
        }),
        ('Auditoría', {
            'fields': ('fecha_registro', 'fecha_actualizacion'),
            'classes': ('collapse',)
        }),
    )


@admin.register(CarritoItem)
class CarritoItemAdmin(admin.ModelAdmin):
    list_display = ['usuario', 'producto', 'cantidad', 'subtotal', 'fecha_agregado']
    list_filter = ['fecha_agregado']
    search_fields = ['usuario__username', 'producto__nombre']
    readonly_fields = ['fecha_agregado']
