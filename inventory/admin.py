from django.contrib import admin
from django.utils.html import format_html
from .models import Categoria, Proveedor, Producto, HistorialPrecio, MovimientoStock, Merma, Alerta


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'descripcion']
    search_fields = ['nombre']


@admin.register(Proveedor)
class ProveedorAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'contacto', 'telefono', 'email', 'activo', 'fecha_registro']
    list_filter = ['activo', 'fecha_registro']
    search_fields = ['nombre', 'contacto', 'email']
    date_hierarchy = 'fecha_registro'


class HistorialPrecioInline(admin.TabularInline):
    model = HistorialPrecio
    extra = 0
    readonly_fields = ['precio_anterior', 'precio_nuevo', 'fecha_cambio', 'usuario']
    can_delete = False


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = [
        'nombre', 'categoria', 'stock_display', 'precio_display',
        'temporada', 'estado_vencimiento', 'activo'
    ]
    list_filter = ['categoria', 'temporada', 'activo', 'es_cuarta_gama', 'es_granel']
    search_fields = ['nombre', 'descripcion']
    readonly_fields = ['fecha_creacion', 'fecha_actualizacion']
    inlines = [HistorialPrecioInline]

    fieldsets = (
        ('Información General', {
            'fields': ('nombre', 'categoria', 'proveedor', 'descripcion', 'imagen', 'activo')
        }),
        ('Stock y Precio', {
            'fields': ('stock_actual', 'stock_minimo', 'precio', 'unidad')
        }),
        ('Fechas', {
            'fields': ('fecha_ingreso', 'fecha_vencimiento')
        }),
        ('Características', {
            'fields': ('temporada', 'es_cuarta_gama', 'es_granel')
        }),
        ('Auditoría', {
            'fields': ('fecha_creacion', 'fecha_actualizacion'),
            'classes': ('collapse',)
        }),
    )

    def stock_display(self, obj):
        color = 'red' if obj.stock_bajo else 'green'
        return format_html(
            '<span style="color: {};">{} {}</span>',
            color,
            obj.stock_actual,
            obj.get_unidad_display()
        )
    stock_display.short_description = 'Stock'

    def precio_display(self, obj):
        return f"${obj.precio:,.0f}"
    precio_display.short_description = 'Precio'

    def estado_vencimiento(self, obj):
        if obj.vencido:
            return format_html('<span style="color: red; font-weight: bold;">VENCIDO</span>')
        elif obj.proximo_a_vencer:
            dias = obj.dias_para_vencer
            return format_html(
                '<span style="color: orange; font-weight: bold;">Vence en {} días</span>',
                dias
            )
        elif obj.fecha_vencimiento:
            return format_html('<span style="color: green;">OK ({} días)</span>', obj.dias_para_vencer)
        return '-'
    estado_vencimiento.short_description = 'Estado'


@admin.register(MovimientoStock)
class MovimientoStockAdmin(admin.ModelAdmin):
    list_display = ['producto', 'tipo', 'cantidad', 'stock_anterior', 'stock_nuevo', 'fecha', 'usuario']
    list_filter = ['tipo', 'fecha']
    search_fields = ['producto__nombre', 'observaciones']
    date_hierarchy = 'fecha'
    readonly_fields = ['fecha', 'usuario', 'stock_anterior', 'stock_nuevo']


@admin.register(Merma)
class MermaAdmin(admin.ModelAdmin):
    list_display = ['producto', 'cantidad', 'motivo', 'costo_perdida_display', 'fecha', 'usuario']
    list_filter = ['motivo', 'fecha']
    search_fields = ['producto__nombre', 'descripcion']
    date_hierarchy = 'fecha'
    readonly_fields = ['fecha', 'usuario', 'costo_perdida']

    def costo_perdida_display(self, obj):
        return f"${obj.costo_perdida:,.0f}"
    costo_perdida_display.short_description = 'Costo Pérdida'


@admin.register(Alerta)
class AlertaAdmin(admin.ModelAdmin):
    list_display = ['tipo', 'producto', 'mensaje', 'fecha_creacion', 'vista_display', 'activa']
    list_filter = ['tipo', 'vista', 'activa', 'fecha_creacion']
    search_fields = ['producto__nombre', 'mensaje']
    date_hierarchy = 'fecha_creacion'
    readonly_fields = ['fecha_creacion', 'fecha_vista']
    actions = ['marcar_como_vista']

    def vista_display(self, obj):
        if obj.vista:
            return format_html('<span style="color: green;">✓ Vista</span>')
        return format_html('<span style="color: red;">✗ No vista</span>')
    vista_display.short_description = 'Estado'

    def marcar_como_vista(self, request, queryset):
        for alerta in queryset:
            alerta.marcar_vista()
        self.message_user(request, f"{queryset.count()} alertas marcadas como vistas.")
    marcar_como_vista.short_description = "Marcar como vista"
