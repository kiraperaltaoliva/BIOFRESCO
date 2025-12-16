# Sistema Biofresco - Gestión de Inventario y Tienda

Sistema web desarrollado en Django para la gestión de inventario, control de mermas, alertas automáticas y tienda en línea para Biofresco - distribuidora de verduras frescas.

## Características Principales

### Módulo de Administración
- **Control Total de Inventario**
  - Gestión de productos con stock actual y mínimo
  - Control de fechas de vencimiento
  - Registro de proveedores y categorías
  - Historial de cambios de precios

- **Sistema de Alertas Automáticas**
  - Alerta de stock bajo
  - Alerta de productos próximos a vencer (5 días)
  - Alerta de productos vencidos
  - Panel de alertas activas en dashboard

- **Control de Mermas**
  - Registro de mermas por motivo
  - Cálculo automático de costos de pérdida
  - Estadísticas mensuales de mermas

- **Gestión de Pedidos**
  - Visualización de pedidos pendientes
  - Confirmación automática con descuento de stock
  - Estados de pedido (Pendiente, Confirmado, Preparando, Enviado, Entregado)
  - Historial completo de movimientos de stock

- **Dashboard Administrativo**
  - KPIs principales (alertas, pedidos, productos, mermas)
  - Productos críticos (stock bajo, próximos a vencer)
  - Top 10 productos más vendidos
  - Movimientos recientes de stock

### Módulo de Clientes
- **Tienda con Tema de Verano**
  - Interfaz amigable con colores verdes, amarillos y naranjas
  - Sección especial de productos de temporada de verano
  - Búsqueda de productos
  - Catálogo completo con imágenes

- **Carrito de Compras**
  - Agregar/eliminar productos
  - Actualizar cantidades
  - Validación de stock disponible
  - Descuento automático de stock al finalizar compra

- **Gestión de Pedidos**
  - Historial de pedidos
  - Seguimiento de estado
  - Confirmación automática

## Tecnologías Utilizadas

- **Backend:** Django 5.0
- **Base de Datos:** SQLite3
- **Frontend:** Bootstrap 5, Bootstrap Icons
- **Python:** 3.14

## Instalación y Configuración

### 1. Clonar el repositorio o descargar los archivos

```bash
cd d:\Kira\BioBiofresco
```

### 2. Instalar dependencias

```bash
python -m pip install -r requirements.txt
```

### 3. Ejecutar migraciones (ya ejecutadas)

```bash
python manage.py makemigrations
python manage.py migrate
```

### 4. Crear datos de prueba (ya ejecutado)

```bash
python create_sample_data.py
```

### 5. Iniciar el servidor

```bash
python manage.py runserver
```

El servidor estará disponible en: http://localhost:8000

## Credenciales de Acceso

### Administrador
- **Usuario:** admin
- **Contraseña:** admin123
- **URL Admin:** http://localhost:8000/admin/
- **URL Dashboard:** http://localhost:8000/dashboard/

### Cliente de Prueba
- **Usuario:** cliente1
- **Contraseña:** cliente123
- **URL Tienda:** http://localhost:8000/

**Nota Importante:** Al acceder a http://localhost:8000/ serás redirigido automáticamente a la página de login. Después de iniciar sesión, accederás a la tienda.

## Estructura del Proyecto

```
BioBiofresco/
├── biofresco_system/          # Configuración principal
│   ├── settings.py            # Configuraciones del proyecto
│   ├── urls.py                # URLs principales
│   └── wsgi.py
├── inventory/                 # App de inventario
│   ├── models.py             # Modelos: Producto, Alerta, Merma, etc.
│   ├── admin.py              # Configuración del admin
│   ├── signals.py            # Señales para alertas automáticas
│   └── views.py
├── clients/                   # App de clientes
│   ├── models.py             # Modelos: Cliente, CarritoItem
│   ├── admin.py              # Configuración del admin
│   ├── views.py              # Vistas de tienda y carrito
│   └── urls.py               # URLs de clientes
├── orders/                    # App de pedidos
│   ├── models.py             # Modelos: Pedido, DetallePedido
│   ├── admin.py              # Configuración del admin
│   └── views.py
├── dashboard/                 # App de dashboard
│   └── views.py              # Vista del dashboard administrativo
├── templates/                 # Templates HTML
│   ├── base.html             # Template base
│   ├── clients/              # Templates de clientes
│   ├── dashboard/            # Templates de dashboard
│   └── registration/         # Templates de autenticación
├── static/                    # Archivos estáticos
├── media/                     # Archivos multimedia
└── manage.py
```

## Modelos de Base de Datos

### Inventory App
- **Proveedor:** Información de proveedores
- **Categoria:** Categorías de productos
- **Producto:** Productos con stock, precios, fechas de vencimiento
- **HistorialPrecio:** Registro de cambios de precio
- **MovimientoStock:** Entrada/Salida/Merma/Ajuste de stock
- **Merma:** Registro de mermas con motivo y costo
- **Alerta:** Alertas automáticas del sistema

### Clients App
- **Cliente:** Información de clientes (Horeca, Retail, etc.)
- **CarritoItem:** Items del carrito de compras

### Orders App
- **Pedido:** Pedidos de clientes
- **DetallePedido:** Líneas de productos en pedidos

## Funcionalidades Destacadas

### Sistema de Alertas Automáticas
Las alertas se generan automáticamente mediante signals de Django cuando:
- El stock de un producto cae por debajo del mínimo
- Un producto está próximo a vencer (5 días o menos)
- Un producto ha vencido

### Descuento Automático de Stock
Al confirmar un pedido:
1. Se verifica el stock disponible
2. Se descuenta automáticamente del inventario
3. Se registra el movimiento de stock
4. Se actualiza el estado del pedido

### Control de Vencimientos
- Cálculo automático de días para vencer
- Filtros en dashboard para productos críticos
- Alertas visuales por color según estado

## Datos de Prueba Incluidos

El script `create_sample_data.py` crea:
- 5 categorías de productos
- 3 proveedores
- 12 productos (frutas y verduras de verano)
- 1 cliente de prueba (Restaurant El Sabor)
- Usuarios admin y cliente

## Próximas Mejoras Sugeridas

1. **Reportes y Estadísticas**
   - Gráficos de ventas
   - Predicción de compras
   - Análisis de mermas

2. **Integración ERP**
   - Sincronización con sistema contable
   - Facturación electrónica

3. **Sistema GPS**
   - Seguimiento de camiones
   - Optimización de rutas

4. **App Móvil**
   - Aplicación nativa para clientes
   - Notificaciones push

5. **Imágenes de Productos**
   - Agregar imágenes reales a los productos
   - Galería de imágenes

## Soporte

Para consultas o problemas, contactar al equipo de desarrollo.

---

**Biofresco** - Verduras Frescas para Chile 🍅🥬🌽
Desde La Calera, con amor y frescura
