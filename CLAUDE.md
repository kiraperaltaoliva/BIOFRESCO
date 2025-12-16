# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Biofresco is a Django-based inventory management and online store system for a fresh produce (fruits and vegetables) distributor in Chile. The system has two main interfaces:
- **Customer storefront** at `/` - Shopping experience for clients
- **Admin panel** at `/manage/` - Custom administrative interface (not Django admin)

## Commands

```bash
# Install dependencies
python -m pip install -r requirements.txt

# Run migrations
python manage.py makemigrations
python manage.py migrate

# Start development server
python manage.py runserver         # Default port 8000
python manage.py runserver 8080    # Custom port

# Create superuser
python manage.py createsuperuser

# Populate test data
python poblar_todo.py
```

## Architecture

### Django Apps

- **biofresco_system/** - Main project configuration
  - `settings.py` - Django settings (SQLite database, Spanish locale)
  - `urls.py` - Root URL routing
  - `admin_urls.py` - Custom admin panel URLs under `/manage/`

- **inventory/** - Product and stock management
  - Models: `Proveedor`, `Categoria`, `Producto`, `HistorialPrecio`, `MovimientoStock`, `Merma`, `Alerta`
  - `admin_views.py` - CRUD views for admin panel
  - `signals.py` - Auto-generates alerts for low stock and expiring products

- **clients/** - Customer management
  - Models: `Cliente`, `CarritoItem`
  - `views.py` - Storefront views (tienda, carrito)
  - `admin_views.py` - Client CRUD for admin panel

- **orders/** - Order processing
  - Models: `Pedido`, `DetallePedido`
  - `admin_views.py` - Order management
  - `admin_crear_pedido_views.py` - 3-step order creation wizard using session storage

- **dashboard/** - Admin dashboard with KPIs

### Key Patterns

**Stock Movement Traceability**: All stock changes (orders, waste/merma, adjustments) create `MovimientoStock` records with before/after stock levels.

**Order Confirmation Flow**: `Pedido.confirmar_pedido()` validates stock availability, decrements product stock, and creates `MovimientoStock` entries atomically.

**Alert System**: Django signals in `inventory/signals.py` automatically create alerts when products have low stock or are near expiration.

**Product Images**: Products can have either uploaded images (`imagen` field) or external URLs (`imagen_url`). The `get_imagen_url()` method prioritizes URL over uploaded file.

### URL Structure

- `/` - Store home (requires login)
- `/login/`, `/logout/`, `/registro/` - Authentication
- `/tienda/` - Client storefront routes
- `/manage/` - Custom admin panel
- `/admin/` - Django default admin (less used)
- `/dashboard/` - Admin dashboard

### Client Types

Clients are categorized by `tipo_cliente`: HORECA (hotels/restaurants), RETAIL, CADENA (fast food chains), HOSPITAL, PARTICULAR, OTRO.

## Test Users

- **Admin**: admin / admin123
- **Cliente**: cliente1 / cliente123
