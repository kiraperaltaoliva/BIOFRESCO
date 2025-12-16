from django.contrib import admin
from django.utils.html import format_html
from .models import Pedido, DetallePedido


class DetallePedidoInline(admin.TabularInline):
    model = DetallePedido
    extra = 1
    readonly_fields = ['subtotal']


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = [
        'numero_pedido', 'cliente', 'estado_display', 'tipo_entrega',
        'total_display', 'fecha_pedido', 'fecha_entrega_estimada'
    ]
    list_filter = ['estado', 'tipo_entrega', 'fecha_pedido']
    search_fields = ['numero_pedido', 'cliente__nombre_empresa', 'observaciones']
    date_hierarchy = 'fecha_pedido'
    readonly_fields = ['numero_pedido', 'fecha_pedido', 'fecha_actualizacion', 'total_productos', 'subtotal', 'total']
    inlines = [DetallePedidoInline]
    actions = ['confirmar_pedidos']

    fieldsets = (
        ('Información del Pedido', {
            'fields': ('numero_pedido', 'cliente', 'usuario', 'estado', 'tipo_entrega')
        }),
        ('Fechas', {
            'fields': ('fecha_pedido', 'fecha_entrega_estimada', 'fecha_entrega_real', 'fecha_actualizacion')
        }),
        ('Totales', {
            'fields': ('total_productos', 'subtotal', 'total')
        }),
        ('Observaciones', {
            'fields': ('observaciones', 'motivo_rechazo')
        }),
    )

    def estado_display(self, obj):
        colores = {
            'PENDIENTE': 'orange',
            'CONFIRMADO': 'blue',
            'PREPARANDO': 'purple',
            'ENVIADO': 'teal',
            'ENTREGADO': 'green',
            'CANCELADO': 'gray',
            'RECHAZADO': 'red',
        }
        color = colores.get(obj.estado, 'black')
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color,
            obj.get_estado_display()
        )
    estado_display.short_description = 'Estado'

    def total_display(self, obj):
        return f"${obj.total:,.0f}"
    total_display.short_description = 'Total'

    def confirmar_pedidos(self, request, queryset):
        confirmados = 0
        errores = 0
        for pedido in queryset:
            if pedido.confirmar_pedido():
                confirmados += 1
            else:
                errores += 1

        if confirmados:
            self.message_user(request, f"{confirmados} pedido(s) confirmado(s) exitosamente.")
        if errores:
            self.message_user(
                request,
                f"{errores} pedido(s) no pudieron ser confirmados (sin stock o ya confirmados).",
                level='ERROR'
            )
    confirmar_pedidos.short_description = "Confirmar pedidos seleccionados"

    def save_formset(self, request, form, formset, change):
        instances = formset.save(commit=False)
        for instance in instances:
            if isinstance(instance, DetallePedido):
                if not instance.precio_unitario:
                    instance.precio_unitario = instance.producto.precio
            instance.save()
        formset.save_m2m()
        # Recalcular totales del pedido
        form.instance.calcular_totales()


@admin.register(DetallePedido)
class DetallePedidoAdmin(admin.ModelAdmin):
    list_display = ['pedido', 'producto', 'cantidad', 'precio_unitario', 'subtotal']
    list_filter = ['pedido__fecha_pedido']
    search_fields = ['pedido__numero_pedido', 'producto__nombre']
    readonly_fields = ['subtotal']
