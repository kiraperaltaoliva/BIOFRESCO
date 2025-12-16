from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):
    """
    Perfil extendido de usuario con rol y datos adicionales.

    ROLES DEL SISTEMA:
    - ADMIN: Dueno/Administrador - Control total del sistema
    - COMPRAS: Encargado de Compras - Proveedores, compras, stock entrante, productos flash
    - BODEGUERO: Bodeguero - Verificar stock, ajustar inventario, registrar mermas
    - OPERADOR: Operador de Pedidos - Crear/aprobar pedidos, gestionar clientes
    - DESPACHO: Preparador/Despacho - Preparar pedidos, asignar camiones, entregar
    """

    ROL_CHOICES = [
        ('ADMIN', 'Administrador'),
        ('COMPRAS', 'Encargado de Compras'),
        ('BODEGUERO', 'Bodeguero'),
        ('OPERADOR', 'Operador de Pedidos'),
        ('DESPACHO', 'Preparador/Despacho'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile',
        verbose_name='Usuario'
    )
    rol = models.CharField(
        max_length=20,
        choices=ROL_CHOICES,
        default='OPERADOR',
        verbose_name='Rol'
    )
    telefono = models.CharField(
        max_length=20,
        blank=True,
        verbose_name='Telefono'
    )
    fecha_ingreso = models.DateField(
        null=True,
        blank=True,
        verbose_name='Fecha de Ingreso'
    )
    activo = models.BooleanField(
        default=True,
        verbose_name='Activo'
    )

    # Auditoria
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Perfil de Usuario'
        verbose_name_plural = 'Perfiles de Usuario'
        ordering = ['user__username']

    def __str__(self):
        return f"{self.user.username} - {self.get_rol_display()}"

    @property
    def es_admin(self):
        """Verifica si el usuario es administrador/dueno"""
        return self.rol == 'ADMIN' or self.user.is_superuser

    @property
    def es_compras(self):
        """Verifica si el usuario es encargado de compras"""
        return self.rol == 'COMPRAS'

    @property
    def es_bodeguero(self):
        """Verifica si el usuario es bodeguero"""
        return self.rol == 'BODEGUERO'

    @property
    def es_operador(self):
        """Verifica si el usuario es operador de pedidos"""
        return self.rol == 'OPERADOR'

    @property
    def es_despacho(self):
        """Verifica si el usuario es preparador/despacho"""
        return self.rol == 'DESPACHO'

    def tiene_rol(self, *roles):
        """Verifica si el usuario tiene alguno de los roles especificados"""
        roles_upper = [r.upper() for r in roles]
        if self.user.is_superuser:
            return True
        return self.rol in roles_upper

    # ========== PERMISOS DE COMPRAS ==========
    def puede_gestionar_proveedores(self):
        """Encargado de compras y admin pueden gestionar proveedores"""
        return self.tiene_rol('ADMIN', 'COMPRAS')

    def puede_registrar_compras(self):
        """Encargado de compras y admin pueden registrar compras"""
        return self.tiene_rol('ADMIN', 'COMPRAS')

    def puede_ingresar_stock(self):
        """Encargado de compras y admin pueden ingresar stock nuevo"""
        return self.tiene_rol('ADMIN', 'COMPRAS')

    def puede_gestionar_productos_flash(self):
        """Encargado de compras y admin pueden gestionar productos flash"""
        return self.tiene_rol('ADMIN', 'COMPRAS')

    # ========== PERMISOS DE BODEGA ==========
    def puede_ver_inventario(self):
        """Bodeguero, compras y admin pueden ver inventario"""
        return self.tiene_rol('ADMIN', 'COMPRAS', 'BODEGUERO')

    def puede_confirmar_stock(self):
        """Bodeguero y admin pueden confirmar/verificar stock"""
        return self.tiene_rol('ADMIN', 'BODEGUERO')

    def puede_ajustar_stock(self):
        """Bodeguero y admin pueden ajustar stock real"""
        return self.tiene_rol('ADMIN', 'BODEGUERO')

    def puede_registrar_mermas(self):
        """Bodeguero y admin pueden registrar mermas"""
        return self.tiene_rol('ADMIN', 'BODEGUERO')

    # ========== PERMISOS DE PEDIDOS ==========
    def puede_crear_pedidos(self):
        """Operador y admin pueden crear pedidos"""
        return self.tiene_rol('ADMIN', 'OPERADOR')

    def puede_aprobar_pedidos(self):
        """Operador y admin pueden aprobar pedidos"""
        return self.tiene_rol('ADMIN', 'OPERADOR')

    def puede_cancelar_pedidos(self):
        """Operador y admin pueden cancelar pedidos"""
        return self.tiene_rol('ADMIN', 'OPERADOR')

    def puede_gestionar_clientes(self):
        """Operador y admin pueden gestionar clientes"""
        return self.tiene_rol('ADMIN', 'OPERADOR')

    # ========== PERMISOS DE DESPACHO ==========
    def puede_preparar_pedidos(self):
        """Despacho y admin pueden preparar pedidos"""
        return self.tiene_rol('ADMIN', 'DESPACHO')

    def puede_asignar_camiones(self):
        """Despacho y admin pueden asignar camiones"""
        return self.tiene_rol('ADMIN', 'DESPACHO')

    def puede_marcar_entregado(self):
        """Despacho y admin pueden marcar pedidos como entregados"""
        return self.tiene_rol('ADMIN', 'DESPACHO')

    def puede_ver_pedidos(self):
        """Todos los roles pueden ver pedidos"""
        return self.tiene_rol('ADMIN', 'COMPRAS', 'BODEGUERO', 'OPERADOR', 'DESPACHO')

    # ========== PERMISOS DE SISTEMA ==========
    def puede_gestionar_usuarios(self):
        """Solo admin puede gestionar usuarios"""
        return self.tiene_rol('ADMIN')

    def puede_ver_reportes(self):
        """Admin y compras pueden ver reportes"""
        return self.tiene_rol('ADMIN', 'COMPRAS')
