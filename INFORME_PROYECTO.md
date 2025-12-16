# Informe del Proyecto: Sistema de Gestión de Inventario Biofresco

## 1. Descripción General

**Biofresco** es un sistema web de gestión de inventario diseñado específicamente para la distribución de frutas y verduras frescas. El sistema permite administrar productos, pedidos, clientes, stock y mermas de manera integral.

### Tecnologías Utilizadas
- **Framework:** Django 5.0 (Python)
- **Base de datos:** SQLite (desarrollo)
- **Frontend:** Bootstrap 5 + Bootstrap Icons
- **Servidor:** Django Development Server (Puerto 8080)

---

## 2. Arquitectura del Sistema

### Estructura de Aplicaciones Django

```
biofresco_system/          # Configuración principal del proyecto
├── settings.py            # Configuración (base de datos, apps, middleware)
├── urls.py                # URLs principales
└── admin_urls.py          # URLs del panel administrativo

inventory/                 # Gestión de inventario
├── models.py              # Modelos: Producto, Categoria, Proveedor, Merma, MovimientoStock
├── admin_views.py         # Vistas CRUD para administrador
└── forms.py               # Formularios de productos, mermas, movimientos

clients/                   # Gestión de clientes
├── models.py              # Modelos: Cliente, CarritoItem
├── admin_views.py         # CRUD de clientes
└── forms.py               # Formularios de registro y cliente

orders/                    # Gestión de pedidos
├── models.py              # Modelos: Pedido, DetallePedido
├── admin_views.py         # Gestión de pedidos
└── admin_crear_pedido_views.py  # Wizard de creación de pedidos (3 pasos)
```

---

## 3. Funcionalidades Implementadas

### 3.1 Sistema de Autenticación
```python
# clients/forms.py - RegistroForm
class RegistroForm(UserCreationForm):
    def save(self, commit=True):
        user = super().save(commit=False)
        if commit:
            user.save()
            Cliente.objects.create(usuario=user, ...)
```
- **Login/Logout** con redirección configurada
- **Registro de usuarios** con creación automática de perfil de cliente
- **Autenticación basada en Django User**

### 3.2 Gestión de Productos
```python
# inventory/models.py - Modelo Producto
class Producto(models.Model):
    nombre = models.CharField(max_length=200)
    categoria = models.ForeignKey(Categoria, ...)
    proveedor = models.ForeignKey(Proveedor, ...)
    stock_actual = models.DecimalField(...)
    precio = models.DecimalField(...)
    imagen_url = models.URLField(...)  # Imágenes desde URLs externas

    @property
    def stock_bajo(self):
        return self.stock_actual <= self.stock_minimo
```

**Funcionalidades:**
- CRUD completo (Crear, Leer, Actualizar, Eliminar)
- Gestión de stock con alertas de stock bajo
- Soporte de imágenes mediante URLs (Unsplash)
- Clasificación por categorías y proveedores
- 33 productos precargados con imágenes

### 3.3 Gestión de Clientes
```python
# clients/models.py - Modelo Cliente
class Cliente(models.Model):
    TIPO_CHOICES = [
        ('HORECA', 'Hoteles, Restaurantes, Casinos'),
        ('RETAIL', 'Retail'),
        ('PARTICULAR', 'Cliente Particular'),
        ...
    ]
    nombre_empresa = models.CharField(...)
    tipo_cliente = models.CharField(choices=TIPO_CHOICES)
    permite_entregas_flash = models.BooleanField(...)
```

**Tipos de clientes soportados:**
- HORECA (Hoteles, Restaurantes, Casinos)
- Retail (Supermercados)
- Particulares
- Hospitales
- Cadenas de comida rápida

### 3.4 Sistema de Pedidos (Wizard de 3 Pasos)
```python
# orders/admin_crear_pedido_views.py
@staff_member_required
def pedido_crear_paso1(request):
    """Paso 1: Seleccionar cliente"""
    request.session['pedido_cliente_id'] = cliente_id

@staff_member_required
def pedido_crear_paso2(request):
    """Paso 2: Agregar productos al carrito"""
    request.session['pedido_carrito'] = carrito

@staff_member_required
def pedido_crear_paso3(request):
    """Paso 3: Confirmar y crear pedido"""
    with transaction.atomic():
        pedido = Pedido.objects.create(...)
        if auto_confirmar:
            pedido.confirmar_pedido()  # Descuenta stock automáticamente
```

**Características:**
- Proceso guiado de 3 pasos (Cliente → Productos → Confirmación)
- Almacenamiento en sesión entre pasos
- Validación de stock en tiempo real
- Opción de auto-confirmar y descontar stock
- Estados: PENDIENTE, CONFIRMADO, EN_PREPARACION, ENTREGADO, CANCELADO

### 3.5 Control de Mermas
```python
# inventory/models.py - Modelo Merma
class Merma(models.Model):
    MOTIVO_CHOICES = [
        ('VENCIMIENTO', 'Vencimiento'),
        ('DAÑO', 'Daño/Deterioro'),
        ('RECHAZO_CLIENTE', 'Rechazo del cliente'),
        ...
    ]
    producto = models.ForeignKey(Producto, ...)
    cantidad = models.DecimalField(...)
    motivo = models.CharField(choices=MOTIVO_CHOICES)

    def save(self, *args, **kwargs):
        self.costo_perdida = self.cantidad * self.producto.precio
```

**Funcionalidades:**
- Registro de mermas con motivo y descripción
- Cálculo automático del costo de pérdida
- **Edición de mermas** con ajuste de stock
- **Eliminación de mermas** con restauración de stock
- Creación de movimientos de stock asociados

### 3.6 Trazabilidad de Stock
```python
# inventory/models.py - MovimientoStock
class MovimientoStock(models.Model):
    TIPO_CHOICES = [
        ('ENTRADA', 'Entrada'),
        ('SALIDA', 'Salida'),
        ('MERMA', 'Merma'),
        ('AJUSTE', 'Ajuste'),
    ]
    stock_anterior = models.DecimalField(...)
    stock_nuevo = models.DecimalField(...)
    usuario = models.ForeignKey(User, ...)
    observaciones = models.TextField(...)
```

**Registro automático de movimientos en:**
- Creación de pedidos confirmados
- Registro de mermas
- Edición/eliminación de mermas
- Ajustes manuales de inventario

---

## 4. Panel Administrativo Personalizado

### Diseño Visual
```css
/* templates/base_admin.html */
:root {
    --bio-green: #2d5016;
    --bio-light-green: #4a7c2c;
    --bio-yellow: #ffd700;
    --bio-orange: #ff8c00;
}
```

**Características:**
- Tema verde personalizado ("Biofresco")
- Sidebar con navegación por secciones
- Botones grandes e intuitivos
- Diseño responsive con Bootstrap 5
- Iconografía consistente (Bootstrap Icons)

### Secciones del Panel Admin
- **Dashboard:** Resumen general (productos, pedidos, alertas)
- **Productos:** CRUD completo con gestión de stock
- **Categorías:** Organización de productos
- **Proveedores:** Gestión de proveedores
- **Clientes:** CRUD de clientes con tipos diferenciados
- **Pedidos:** Listado, creación wizard, cambio de estado
- **Movimientos:** Historial de cambios de stock
- **Mermas:** Registro y gestión de pérdidas

---

## 5. Scripts de Utilidad

### Script de Limpieza
```python
# limpiar_productos_duplicados.py
# Elimina productos duplicados y transfiere referencias
DetallePedido.objects.filter(producto=eliminar).update(producto=mantener)
MovimientoStock.objects.filter(producto=eliminar).update(producto=mantener)
producto_mantener.stock_actual += producto_eliminar.stock_actual
```

### Script de Población de Datos
```python
# poblar_base_datos_completa.py
# Genera datos de prueba completos:
# - 11 Proveedores
# - 8 Categorías
# - 33 Productos con imágenes
# - 4 Clientes de diferentes tipos
# - 11 Pedidos con estados variados
# - 27 Movimientos de stock
# - 9 Mermas con diferentes motivos
```

---

## 6. Configuración Técnica

### Configuración de URLs
```python
# biofresco_system/urls.py
urlpatterns = [
    path('', views.tienda, name='tienda'),
    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('registro/', views.registro, name='registro'),
    path('manage/', include('biofresco_system.admin_urls')),  # Panel admin
]
```

### Base de Datos
```python
# settings.py
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}
```

---

## 7. Funcionalidades Pendientes

### Prioridad Alta
1. **Sistema de Reportes**
   - Reportes de ventas por periodo
   - Reportes de mermas por motivo
   - Gráficos de stock y rotación de productos

2. **Gestión de Entregas**
   - Programación de entregas
   - Seguimiento de pedidos en ruta
   - Integración con rutas de entrega

3. **Alertas Automáticas**
   - Notificaciones de stock bajo
   - Alertas de productos próximos a vencer
   - Notificaciones por email

### Prioridad Media
4. **Sistema de Precios Dinámicos**
   - Precios por tipo de cliente
   - Descuentos por volumen
   - Historial de cambios de precios

5. **Carrito de Compras para Clientes**
   - Los clientes pueden crear sus propios pedidos
   - Confirmación pendiente del administrador

6. **Gestión de Pagos**
   - Registro de pagos por pedido
   - Estados de cuenta por cliente
   - Cuentas por cobrar

### Prioridad Baja
7. **Dashboard con Métricas**
   - KPIs de ventas y mermas
   - Gráficos de tendencias
   - Productos más vendidos

8. **API REST**
   - Endpoints para integración externa
   - Aplicación móvil futura

9. **Gestión de Usuarios Avanzada**
   - Roles y permisos personalizados
   - Vendedores con comisiones
   - Auditoria de acciones

---

## 8. Ejecución del Proyecto

### Comandos Principales
```bash
# Iniciar servidor
python manage.py runserver 8080

# Crear superusuario
python manage.py createsuperuser

# Poblar datos de prueba
python poblar_base_datos_completa.py

# Limpiar duplicados
python limpiar_productos_duplicados.py

# Migraciones
python manage.py makemigrations
python manage.py migrate
```

### URLs de Acceso
- **Tienda/Login:** http://127.0.0.1:8080/
- **Panel Admin:** http://127.0.0.1:8080/manage/
- **Registro:** http://127.0.0.1:8080/registro/

### Usuarios de Prueba
- **Admin:** (tu superusuario)
- **Clientes:**
  - `restaurante1` / `test123`
  - `supermercado1` / `test123`
  - `particular1` / `test123`
  - `hospital1` / `test123`

---

## 9. Conclusiones

### Logros Principales
✅ Sistema completo de gestión de inventario
✅ Panel administrativo personalizado e intuitivo
✅ Trazabilidad completa de stock y movimientos
✅ Wizard de pedidos con validación de stock
✅ Gestión de mermas con restauración de stock
✅ Base de datos poblada con 33 productos

### Ventajas del Sistema
- **Especializado:** Diseñado específicamente para distribución de productos frescos
- **Trazabilidad:** Registro completo de todos los movimientos de stock
- **Intuitivo:** Interfaz amigable con tema visual coherente
- **Escalable:** Arquitectura Django permite crecimiento futuro

### Próximos Pasos Recomendados
1. Implementar sistema de reportes básicos
2. Agregar alertas automáticas por email
3. Desarrollar carrito de compras para clientes
4. Crear dashboard con métricas visuales

---

**Fecha del informe:** Diciembre 2025
**Versión del sistema:** 1.0
**Estado:** Funcional - En desarrollo activo
