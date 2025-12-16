"""
Script completo para poblar la base de datos desde cero
Incluye: Proveedores especializados, Categorías, Productos con asignación de proveedores,
Clientes, Pedidos, Movimientos, Mermas, Alertas
"""
import os
import sys
import django
from decimal import Decimal
from datetime import datetime, timedelta
import random

# Configurar Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'biofresco_system.settings')
django.setup()

from django.contrib.auth.models import User
from inventory.models import Proveedor, Categoria, Producto, MovimientoStock, Merma, Alerta
from clients.models import Cliente, TipoCliente
from orders.models import Pedido, DetallePedido
from django.utils import timezone
from django.db import transaction

# Para manejar encoding en Windows
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


def limpiar_base_datos():
    """Limpia toda la base de datos (opcional)"""
    print("🗑️  Limpiando base de datos...")
    DetallePedido.objects.all().delete()
    Pedido.objects.all().delete()
    MovimientoStock.objects.all().delete()
    Merma.objects.all().delete()
    Alerta.objects.all().delete()
    Producto.objects.all().delete()
    Categoria.objects.all().delete()
    Proveedor.objects.all().delete()
    Cliente.objects.all().delete()
    User.objects.filter(is_superuser=False).delete()
    TipoCliente.objects.all().delete()
    print("✓ Base de datos limpiada\n")


def crear_proveedores():
    """Crear proveedores especializados por tipo de producto"""
    print("📦 Creando proveedores especializados...")

    proveedores_data = [
        # Proveedores de verduras de hoja
        {
            'nombre': 'Hortalizas Verdes del Valle',
            'contacto': 'Juan Pérez González',
            'telefono': '+56912345001',
            'email': 'ventas@verdesdelvalle.cl',
            'activo': True,
            'especialidad': 'verduras_hoja'
        },
        {
            'nombre': 'Orgánicos La Granja',
            'contacto': 'María González Rojas',
            'telefono': '+56912345002',
            'email': 'info@organicoslagranja.cl',
            'activo': True,
            'especialidad': 'verduras_hoja'
        },
        # Proveedores de raíces y tubérculos
        {
            'nombre': 'Agrícola Campos del Sur',
            'contacto': 'Pedro Muñoz Silva',
            'telefono': '+56912345003',
            'email': 'contacto@camposdelsur.cl',
            'activo': True,
            'especialidad': 'raices'
        },
        {
            'nombre': 'Tubérculos Premium Chile',
            'contacto': 'Carmen Silva Díaz',
            'telefono': '+56912345004',
            'email': 'ventas@tuberculoschile.cl',
            'activo': True,
            'especialidad': 'raices'
        },
        # Proveedores de hortalizas variadas
        {
            'nombre': 'Hortalizas Frescas SpA',
            'contacto': 'Roberto Díaz Muñoz',
            'telefono': '+56912345005',
            'email': 'hortalizas@frescas.cl',
            'activo': True,
            'especialidad': 'hortalizas'
        },
        {
            'nombre': 'Distribuidora Verde Natural',
            'contacto': 'Andrea Torres Vega',
            'telefono': '+56912345006',
            'email': 'ventas@verdenatural.cl',
            'activo': True,
            'especialidad': 'hortalizas'
        },
        # Proveedores de frutas cítricas
        {
            'nombre': 'Cítricos del Norte',
            'contacto': 'Luis Fernández Castro',
            'telefono': '+56912345007',
            'email': 'citricos@delnorte.cl',
            'activo': True,
            'especialidad': 'citricos'
        },
        {
            'nombre': 'Exportadora Frutas Cítricas',
            'contacto': 'Daniela Morales López',
            'telefono': '+56912345008',
            'email': 'export@frutascitrica.cl',
            'activo': True,
            'especialidad': 'citricos'
        },
        # Proveedores de frutas de temporada
        {
            'nombre': 'Frutas del Valle Central',
            'contacto': 'Jorge Ramírez Soto',
            'telefono': '+56912345009',
            'email': 'frutas@vallecentral.cl',
            'activo': True,
            'especialidad': 'frutas_temporada'
        },
        {
            'nombre': 'Agrícola Frutales del Sur',
            'contacto': 'Patricia Vega Muñoz',
            'telefono': '+56912345010',
            'email': 'frutales@delsur.cl',
            'activo': True,
            'especialidad': 'frutas_temporada'
        },
        # Proveedores de berries y frutas premium
        {
            'nombre': 'Berries Premium Export',
            'contacto': 'Ricardo Silva Torres',
            'telefono': '+56912345011',
            'email': 'berries@premium.cl',
            'activo': True,
            'especialidad': 'berries'
        },
        {
            'nombre': 'Frutas Gourmet Chile',
            'contacto': 'Carolina Núñez Pérez',
            'telefono': '+56912345012',
            'email': 'gourmet@frutaschile.cl',
            'activo': True,
            'especialidad': 'berries'
        },
        # Proveedores de frutas importadas
        {
            'nombre': 'Importadora Frutas Tropicales',
            'contacto': 'Miguel Ángel Rojas',
            'telefono': '+56912345013',
            'email': 'tropical@import.cl',
            'activo': True,
            'especialidad': 'tropicales'
        },
        {
            'nombre': 'Global Fruits Trading',
            'contacto': 'Sofía Martínez Lagos',
            'telefono': '+56912345014',
            'email': 'trading@globalfruits.cl',
            'activo': True,
            'especialidad': 'tropicales'
        },
        # Proveedor multi-especialidad (para backup)
        {
            'nombre': 'Distribuidora Integral Biofresco',
            'contacto': 'Gerente General',
            'telefono': '+56912345015',
            'email': 'contacto@integral.cl',
            'activo': True,
            'especialidad': 'general'
        },
    ]

    proveedores = {}
    for data in proveedores_data:
        especialidad = data.pop('especialidad')
        proveedor, created = Proveedor.objects.get_or_create(
            nombre=data['nombre'],
            defaults=data
        )
        if especialidad not in proveedores:
            proveedores[especialidad] = []
        proveedores[especialidad].append(proveedor)

        if created:
            print(f"  ✓ {proveedor.nombre} [{especialidad}]")

    print(f"  Total: {Proveedor.objects.count()} proveedores\n")
    return proveedores


def crear_categorias():
    """Crear categorías"""
    print("📂 Creando categorías...")

    categorias_data = [
        {
            'nombre': 'Verduras de Hoja Verde',
            'descripcion': 'Lechugas, espinacas, acelgas, rúcula, kale',
            'clave': 'verduras_hoja'
        },
        {
            'nombre': 'Verduras de Raíz',
            'descripcion': 'Zanahorias, betarragas, papas, camotes, rabanitos',
            'clave': 'raices'
        },
        {
            'nombre': 'Hortalizas',
            'descripcion': 'Tomates, pepinos, pimientos, berenjenas, zapallitos',
            'clave': 'hortalizas'
        },
        {
            'nombre': 'Crucíferas',
            'descripcion': 'Brócoli, coliflor, repollo, coles de bruselas',
            'clave': 'crucifera'
        },
        {
            'nombre': 'Frutas Cítricas',
            'descripcion': 'Naranjas, limones, mandarinas, pomelos',
            'clave': 'citricos'
        },
        {
            'nombre': 'Frutas de Verano',
            'descripcion': 'Sandías, melones, duraznos, damascos, ciruelas',
            'clave': 'frutas_temporada'
        },
        {
            'nombre': 'Frutas Premium',
            'descripcion': 'Paltas, arándanos, frambuesas, moras, kiwis',
            'clave': 'berries'
        },
        {
            'nombre': 'Manzanas y Peras',
            'descripcion': 'Diferentes variedades de manzanas y peras',
            'clave': 'manzanas_peras'
        },
        {
            'nombre': 'Frutas Tropicales',
            'descripcion': 'Piñas, mangos, plátanos, papayas',
            'clave': 'tropicales'
        },
    ]

    categorias = {}
    for data in categorias_data:
        clave = data.pop('clave')
        categoria, created = Categoria.objects.get_or_create(
            nombre=data['nombre'],
            defaults=data
        )
        categorias[clave] = categoria
        if created:
            print(f"  ✓ {categoria.nombre}")

    print(f"  Total: {len(categorias)} categorías\n")
    return categorias


def asignar_proveedor_inteligente(proveedores_por_especialidad, especialidad):
    """Asigna un proveedor según la especialidad del producto"""
    if especialidad in proveedores_por_especialidad and proveedores_por_especialidad[especialidad]:
        return random.choice(proveedores_por_especialidad[especialidad])
    # Fallback al proveedor general
    if 'general' in proveedores_por_especialidad:
        return proveedores_por_especialidad['general'][0]
    # Último recurso: cualquier proveedor
    return random.choice(list(Proveedor.objects.all()))


def crear_productos(categorias, proveedores_por_especialidad):
    """Crear productos con asignación inteligente de proveedores"""
    print("🥬 Creando productos con proveedores asignados...")

    productos_data = [
        # Verduras de Hoja Verde
        {'nombre': 'Lechuga Hidropónica', 'categoria': 'verduras_hoja', 'especialidad': 'verduras_hoja', 'descripcion': 'Lechuga fresca cultivada en sistema hidropónico', 'imagen_url': 'https://images.unsplash.com/photo-1556801712-76c8eb07bbc9?w=600', 'stock_actual': Decimal('25.00'), 'stock_minimo': Decimal('8.00'), 'precio': Decimal('1800'), 'unidad': 'KG', 'temporada': 'TODO_ANO'},
        {'nombre': 'Espinaca Fresca', 'categoria': 'verduras_hoja', 'especialidad': 'verduras_hoja', 'descripcion': 'Espinaca tierna de hoja verde oscuro', 'imagen_url': 'https://images.unsplash.com/photo-1576045057995-568f588f82fb?w=600', 'stock_actual': Decimal('18.00'), 'stock_minimo': Decimal('6.00'), 'precio': Decimal('2200'), 'unidad': 'KG', 'temporada': 'TODO_ANO'},
        {'nombre': 'Acelga Orgánica', 'categoria': 'verduras_hoja', 'especialidad': 'verduras_hoja', 'descripcion': 'Acelga de cultivo orgánico certificado', 'imagen_url': 'https://images.unsplash.com/photo-1594282486552-05b4d80fbb9f?w=600', 'stock_actual': Decimal('15.00'), 'stock_minimo': Decimal('5.00'), 'precio': Decimal('1900'), 'unidad': 'KG', 'temporada': 'TODO_ANO'},
        {'nombre': 'Rúcula Baby', 'categoria': 'verduras_hoja', 'especialidad': 'verduras_hoja', 'descripcion': 'Rúcula baby de sabor intenso', 'imagen_url': 'https://images.unsplash.com/photo-1622206151226-18ca2c9ab4a1?w=600', 'stock_actual': Decimal('10.00'), 'stock_minimo': Decimal('4.00'), 'precio': Decimal('3500'), 'unidad': 'KG', 'temporada': 'TODO_ANO'},
        {'nombre': 'Kale Super Food', 'categoria': 'verduras_hoja', 'especialidad': 'verduras_hoja', 'descripcion': 'Col rizada, rico en nutrientes', 'imagen_url': 'https://images.unsplash.com/photo-1560200353-ce0a76b1d438?w=600', 'stock_actual': Decimal('12.00'), 'stock_minimo': Decimal('4.00'), 'precio': Decimal('3200'), 'unidad': 'KG', 'temporada': 'TODO_ANO'},

        # Verduras de Raíz
        {'nombre': 'Zanahoria Premium', 'categoria': 'raices', 'especialidad': 'raices', 'descripcion': 'Zanahorias calibre grande, dulces', 'imagen_url': 'https://images.unsplash.com/photo-1598170845058-32b9d6a5da37?w=600', 'stock_actual': Decimal('60.00'), 'stock_minimo': Decimal('20.00'), 'precio': Decimal('1200'), 'unidad': 'KG', 'temporada': 'TODO_ANO'},
        {'nombre': 'Betarraga Roja', 'categoria': 'raices', 'especialidad': 'raices', 'descripcion': 'Betarragas rojas de tamaño mediano', 'imagen_url': 'https://images.unsplash.com/photo-1590502593747-42a996133562?w=600', 'stock_actual': Decimal('35.00'), 'stock_minimo': Decimal('12.00'), 'precio': Decimal('1400'), 'unidad': 'KG', 'temporada': 'TODO_ANO'},
        {'nombre': 'Papa Chilena', 'categoria': 'raices', 'especialidad': 'raices', 'descripcion': 'Papa blanca nacional, ideal para puré', 'imagen_url': 'https://images.unsplash.com/photo-1518977676601-b53f82aba655?w=600', 'stock_actual': Decimal('80.00'), 'stock_minimo': Decimal('25.00'), 'precio': Decimal('900'), 'unidad': 'KG', 'temporada': 'TODO_ANO'},
        {'nombre': 'Camote Naranja', 'categoria': 'raices', 'especialidad': 'raices', 'descripcion': 'Camote dulce, rico en vitamina A', 'imagen_url': 'https://images.unsplash.com/photo-1591205690896-bb89fe1c1b5c?w=600', 'stock_actual': Decimal('45.00'), 'stock_minimo': Decimal('15.00'), 'precio': Decimal('1600'), 'unidad': 'KG', 'temporada': 'TODO_ANO'},
        {'nombre': 'Rabanito Rojo', 'categoria': 'raices', 'especialidad': 'raices', 'descripcion': 'Rabanitos frescos y crujientes', 'imagen_url': 'https://images.unsplash.com/photo-1608797178974-15b35a64ede9?w=600', 'stock_actual': Decimal('8.00'), 'stock_minimo': Decimal('3.00'), 'precio': Decimal('1500'), 'unidad': 'KG', 'temporada': 'TODO_ANO'},

        # Hortalizas
        {'nombre': 'Tomate Cherry', 'categoria': 'hortalizas', 'especialidad': 'hortalizas', 'descripcion': 'Tomates cherry dulces y jugosos', 'imagen_url': 'https://images.unsplash.com/photo-1592924357228-91a4daadcfea?w=600', 'stock_actual': Decimal('30.00'), 'stock_minimo': Decimal('10.00'), 'precio': Decimal('2800'), 'unidad': 'KG', 'temporada': 'TODO_ANO'},
        {'nombre': 'Tomate Redondo', 'categoria': 'hortalizas', 'especialidad': 'hortalizas', 'descripcion': 'Tomate rojo firme para ensaladas', 'imagen_url': 'https://images.unsplash.com/photo-1546470234-78d967e89d38?w=600', 'stock_actual': Decimal('50.00'), 'stock_minimo': Decimal('18.00'), 'precio': Decimal('1800'), 'unidad': 'KG', 'temporada': 'TODO_ANO'},
        {'nombre': 'Pepino Verde', 'categoria': 'hortalizas', 'especialidad': 'hortalizas', 'descripcion': 'Pepino fresco y crujiente', 'imagen_url': 'https://images.unsplash.com/photo-1568584711271-e11e2fe7e8c3?w=600', 'stock_actual': Decimal('28.00'), 'stock_minimo': Decimal('10.00'), 'precio': Decimal('1600'), 'unidad': 'KG', 'temporada': 'TODO_ANO'},
        {'nombre': 'Pimentón Rojo', 'categoria': 'hortalizas', 'especialidad': 'hortalizas', 'descripcion': 'Pimentón rojo dulce y carnoso', 'imagen_url': 'https://images.unsplash.com/photo-1563565375-f3fdfdbefa83?w=600', 'stock_actual': Decimal('22.00'), 'stock_minimo': Decimal('8.00'), 'precio': Decimal('2500'), 'unidad': 'KG', 'temporada': 'TODO_ANO'},
        {'nombre': 'Berenjena Morada', 'categoria': 'hortalizas', 'especialidad': 'hortalizas', 'descripcion': 'Berenjena fresca de piel brillante', 'imagen_url': 'https://images.unsplash.com/photo-1622796238311-f5f2b0c36e3a?w=600', 'stock_actual': Decimal('18.00'), 'stock_minimo': Decimal('6.00'), 'precio': Decimal('2100'), 'unidad': 'KG', 'temporada': 'VERANO'},
        {'nombre': 'Zapallito Italiano', 'categoria': 'hortalizas', 'especialidad': 'hortalizas', 'descripcion': 'Zucchini verde tierno', 'imagen_url': 'https://images.unsplash.com/photo-1584868918653-ef3a61e9e48b?w=600', 'stock_actual': Decimal('26.00'), 'stock_minimo': Decimal('10.00'), 'precio': Decimal('1700'), 'unidad': 'KG', 'temporada': 'TODO_ANO'},

        # Crucíferas
        {'nombre': 'Brócoli Fresco', 'categoria': 'crucifera', 'especialidad': 'hortalizas', 'descripcion': 'Brócoli verde intenso, rico en vitaminas', 'imagen_url': 'https://images.unsplash.com/photo-1584868381647-1d69ad0f9e5e?w=600', 'stock_actual': Decimal('24.00'), 'stock_minimo': Decimal('8.00'), 'precio': Decimal('2400'), 'unidad': 'KG', 'temporada': 'TODO_ANO'},
        {'nombre': 'Coliflor Blanca', 'categoria': 'crucifera', 'especialidad': 'hortalizas', 'descripcion': 'Coliflor de cabeza compacta', 'imagen_url': 'https://images.unsplash.com/photo-1568584711271-6781e66b99d5?w=600', 'stock_actual': Decimal('20.00'), 'stock_minimo': Decimal('7.00'), 'precio': Decimal('2200'), 'unidad': 'KG', 'temporada': 'TODO_ANO'},
        {'nombre': 'Repollo Verde', 'categoria': 'crucifera', 'especialidad': 'hortalizas', 'descripcion': 'Repollo verde firme y compacto', 'imagen_url': 'https://images.unsplash.com/photo-1594756202469-9ff9799b2e4e?w=600', 'stock_actual': Decimal('32.00'), 'stock_minimo': Decimal('12.00'), 'precio': Decimal('1100'), 'unidad': 'KG', 'temporada': 'TODO_ANO'},

        # Frutas Cítricas
        {'nombre': 'Naranja Navel', 'categoria': 'citricos', 'especialidad': 'citricos', 'descripcion': 'Naranja de ombligo, dulce y jugosa', 'imagen_url': 'https://images.unsplash.com/photo-1547514701-42782101795e?w=600', 'stock_actual': Decimal('70.00'), 'stock_minimo': Decimal('25.00'), 'precio': Decimal('1500'), 'unidad': 'KG', 'temporada': 'INVIERNO'},
        {'nombre': 'Limón de Pica', 'categoria': 'citricos', 'especialidad': 'citricos', 'descripcion': 'Limón chileno de Pica, muy ácido', 'imagen_url': 'https://images.unsplash.com/photo-1590502593747-42a996133562?w=600', 'stock_actual': Decimal('45.00'), 'stock_minimo': Decimal('15.00'), 'precio': Decimal('2200'), 'unidad': 'KG', 'temporada': 'TODO_ANO'},
        {'nombre': 'Mandarina Clementina', 'categoria': 'citricos', 'especialidad': 'citricos', 'descripcion': 'Mandarina sin semillas, fácil de pelar', 'imagen_url': 'https://images.unsplash.com/photo-1611080626919-7cf5a9dbab5b?w=600', 'stock_actual': Decimal('55.00'), 'stock_minimo': Decimal('20.00'), 'precio': Decimal('1800'), 'unidad': 'KG', 'temporada': 'INVIERNO'},
        {'nombre': 'Pomelo Rosado', 'categoria': 'citricos', 'especialidad': 'citricos', 'descripcion': 'Pomelo de pulpa rosada', 'imagen_url': 'https://images.unsplash.com/photo-1623040551584-0cc35136ba5d?w=600', 'stock_actual': Decimal('30.00'), 'stock_minimo': Decimal('10.00'), 'precio': Decimal('2000'), 'unidad': 'KG', 'temporada': 'INVIERNO'},

        # Frutas de Verano
        {'nombre': 'Sandía Sin Pepas', 'categoria': 'frutas_temporada', 'especialidad': 'frutas_temporada', 'descripcion': 'Sandía dulce sin semillas', 'imagen_url': 'https://images.unsplash.com/photo-1589984662646-e7b2e4962f18?w=600', 'stock_actual': Decimal('120.00'), 'stock_minimo': Decimal('40.00'), 'precio': Decimal('800'), 'unidad': 'KG', 'temporada': 'VERANO'},
        {'nombre': 'Melón Calameño', 'categoria': 'frutas_temporada', 'especialidad': 'frutas_temporada', 'descripcion': 'Melón tuna dulce y aromático', 'imagen_url': 'https://images.unsplash.com/photo-1571575173700-afb9492e6a50?w=600', 'stock_actual': Decimal('85.00'), 'stock_minimo': Decimal('30.00'), 'precio': Decimal('1200'), 'unidad': 'KG', 'temporada': 'VERANO'},
        {'nombre': 'Durazno Amarillo', 'categoria': 'frutas_temporada', 'especialidad': 'frutas_temporada', 'descripcion': 'Durazno de carozo suelto, jugoso', 'imagen_url': 'https://images.unsplash.com/photo-1629828874514-b3d5bb1d60d7?w=600', 'stock_actual': Decimal('40.00'), 'stock_minimo': Decimal('15.00'), 'precio': Decimal('2500'), 'unidad': 'KG', 'temporada': 'VERANO'},
        {'nombre': 'Ciruela Roja', 'categoria': 'frutas_temporada', 'especialidad': 'frutas_temporada', 'descripcion': 'Ciruelas rojas dulces y firmes', 'imagen_url': 'https://images.unsplash.com/photo-1591619884559-e4e6b81e6e95?w=600', 'stock_actual': Decimal('32.00'), 'stock_minimo': Decimal('12.00'), 'precio': Decimal('2300'), 'unidad': 'KG', 'temporada': 'VERANO'},

        # Frutas Premium / Berries
        {'nombre': 'Palta Hass', 'categoria': 'berries', 'especialidad': 'berries', 'descripcion': 'Palta Hass, cremosa y de excelente sabor', 'imagen_url': 'https://images.unsplash.com/photo-1523049673857-eb18f1d7b578?w=600', 'stock_actual': Decimal('50.00'), 'stock_minimo': Decimal('18.00'), 'precio': Decimal('3500'), 'unidad': 'KG', 'temporada': 'TODO_ANO'},
        {'nombre': 'Arándanos Premium', 'categoria': 'berries', 'especialidad': 'berries', 'descripcion': 'Arándanos frescos de exportación', 'imagen_url': 'https://images.unsplash.com/photo-1498557850523-fd3d118b962e?w=600', 'stock_actual': Decimal('8.00'), 'stock_minimo': Decimal('3.00'), 'precio': Decimal('8500'), 'unidad': 'KG', 'temporada': 'VERANO'},
        {'nombre': 'Frambuesa Fresca', 'categoria': 'berries', 'especialidad': 'berries', 'descripcion': 'Frambuesas delicadas de color rojo intenso', 'imagen_url': 'https://images.unsplash.com/photo-1577069861033-55d04cec4ef5?w=600', 'stock_actual': Decimal('5.00'), 'stock_minimo': Decimal('2.00'), 'precio': Decimal('9200'), 'unidad': 'KG', 'temporada': 'VERANO'},
        {'nombre': 'Mora Silvestre', 'categoria': 'berries', 'especialidad': 'berries', 'descripcion': 'Moras jugosas de la zona sur', 'imagen_url': 'https://images.unsplash.com/photo-1592714042504-150ad0c8e05e?w=600', 'stock_actual': Decimal('6.00'), 'stock_minimo': Decimal('2.00'), 'precio': Decimal('8800'), 'unidad': 'KG', 'temporada': 'VERANO'},
        {'nombre': 'Kiwi Verde', 'categoria': 'berries', 'especialidad': 'berries', 'descripcion': 'Kiwi de pulpa verde, dulce y ácido', 'imagen_url': 'https://images.unsplash.com/photo-1585059895524-72359e06133a?w=600', 'stock_actual': Decimal('35.00'), 'stock_minimo': Decimal('12.00'), 'precio': Decimal('3800'), 'unidad': 'KG', 'temporada': 'TODO_ANO'},
        {'nombre': 'Frutilla Premium', 'categoria': 'berries', 'especialidad': 'berries', 'descripcion': 'Frutillas grandes y dulces', 'imagen_url': 'https://images.unsplash.com/photo-1543158181-e6f9f6712055?w=600', 'stock_actual': Decimal('15.00'), 'stock_minimo': Decimal('5.00'), 'precio': Decimal('5500'), 'unidad': 'KG', 'temporada': 'PRIMAVERA'},

        # Manzanas y Peras
        {'nombre': 'Manzana Fuji', 'categoria': 'manzanas_peras', 'especialidad': 'frutas_temporada', 'descripcion': 'Manzana Fuji dulce y crujiente', 'imagen_url': 'https://images.unsplash.com/photo-1619546813926-a78fa6372cd2?w=600', 'stock_actual': Decimal('65.00'), 'stock_minimo': Decimal('22.00'), 'precio': Decimal('2200'), 'unidad': 'KG', 'temporada': 'TODO_ANO'},
        {'nombre': 'Manzana Granny Smith', 'categoria': 'manzanas_peras', 'especialidad': 'frutas_temporada', 'descripcion': 'Manzana verde ácida, ideal para cocinar', 'imagen_url': 'https://images.unsplash.com/photo-1568702846914-96b305d2aaeb?w=600', 'stock_actual': Decimal('52.00'), 'stock_minimo': Decimal('18.00'), 'precio': Decimal('2000'), 'unidad': 'KG', 'temporada': 'TODO_ANO'},
        {'nombre': 'Pera Packham', 'categoria': 'manzanas_peras', 'especialidad': 'frutas_temporada', 'descripcion': 'Pera verde jugosa de verano', 'imagen_url': 'https://images.unsplash.com/photo-1568516965807-829a24f0bc07?w=600', 'stock_actual': Decimal('48.00'), 'stock_minimo': Decimal('16.00'), 'precio': Decimal('2400'), 'unidad': 'KG', 'temporada': 'VERANO'},
        {'nombre': 'Pera Asiática', 'categoria': 'manzanas_peras', 'especialidad': 'frutas_temporada', 'descripcion': 'Pera redonda, crujiente como manzana', 'imagen_url': 'https://images.unsplash.com/photo-1596930115237-d42c0e6be3d5?w=600', 'stock_actual': Decimal('30.00'), 'stock_minimo': Decimal('10.00'), 'precio': Decimal('3200'), 'unidad': 'KG', 'temporada': 'OTONO'},

        # Frutas Tropicales
        {'nombre': 'Plátano Cavendish', 'categoria': 'tropicales', 'especialidad': 'tropicales', 'descripcion': 'Plátano amarillo, dulce y cremoso', 'imagen_url': 'https://images.unsplash.com/photo-1571771894821-ce9b6c11b08e?w=600', 'stock_actual': Decimal('90.00'), 'stock_minimo': Decimal('30.00'), 'precio': Decimal('1300'), 'unidad': 'KG', 'temporada': 'TODO_ANO'},
        {'nombre': 'Piña Golden', 'categoria': 'tropicales', 'especialidad': 'tropicales', 'descripcion': 'Piña dulce y aromática', 'imagen_url': 'https://images.unsplash.com/photo-1550258987-190a2d41a8ba?w=600', 'stock_actual': Decimal('42.00'), 'stock_minimo': Decimal('15.00'), 'precio': Decimal('2500'), 'unidad': 'KG', 'temporada': 'TODO_ANO'},
        {'nombre': 'Mango Kent', 'categoria': 'tropicales', 'especialidad': 'tropicales', 'descripcion': 'Mango de pulpa dulce sin fibra', 'imagen_url': 'https://images.unsplash.com/photo-1553279768-865429fa0078?w=600', 'stock_actual': Decimal('28.00'), 'stock_minimo': Decimal('10.00'), 'precio': Decimal('3800'), 'unidad': 'KG', 'temporada': 'VERANO'},
        {'nombre': 'Papaya Formosa', 'categoria': 'tropicales', 'especialidad': 'tropicales', 'descripcion': 'Papaya de pulpa anaranjada, digestiva', 'imagen_url': 'https://images.unsplash.com/photo-1617112848923-cc2234396a8d?w=600', 'stock_actual': Decimal('35.00'), 'stock_minimo': Decimal('12.00'), 'precio': Decimal('2200'), 'unidad': 'KG', 'temporada': 'TODO_ANO'},
    ]

    productos_creados = 0
    for data in productos_data:
        categoria_key = data.pop('categoria')
        especialidad = data.pop('especialidad')

        # Asignar proveedor según especialidad
        proveedor = asignar_proveedor_inteligente(proveedores_por_especialidad, especialidad)

        # Agregar fecha de vencimiento aleatoria
        dias_vencer = random.randint(5, 30)
        fecha_vencimiento = (timezone.now() + timedelta(days=dias_vencer)).date()

        producto, created = Producto.objects.get_or_create(
            nombre=data['nombre'],
            defaults={
                **data,
                'categoria': categorias[categoria_key],
                'proveedor': proveedor,
                'fecha_vencimiento': fecha_vencimiento,
            }
        )

        if created:
            productos_creados += 1
            print(f"  ✓ {producto.nombre} → {proveedor.nombre}")

    print(f"  Total: {Producto.objects.count()} productos ({productos_creados} nuevos)\n")
    return list(Producto.objects.all())


def crear_tipos_cliente():
    """Crear tipos de cliente"""
    print("👥 Creando tipos de cliente...")

    tipos_data = [
        {'nombre': 'HORECA Premium', 'descripcion': 'Hoteles y restaurantes de alta categoría'},
        {'nombre': 'Retail Mayorista', 'descripcion': 'Supermercados y distribuidoras'},
        {'nombre': 'Cliente Particular', 'descripcion': 'Consumidores finales'},
        {'nombre': 'Institucional', 'descripcion': 'Hospitales, colegios, casinos institucionales'},
    ]

    tipos = []
    for data in tipos_data:
        tipo, created = TipoCliente.objects.get_or_create(
            nombre=data['nombre'],
            defaults=data
        )
        tipos.append(tipo)
        if created:
            print(f"  ✓ {tipo.nombre}")

    print(f"  Total: {len(tipos)} tipos\n")
    return tipos


def crear_clientes_usuarios():
    """Crear usuarios y clientes"""
    print("🙋 Creando clientes...")

    clientes_data = [
        {
            'username': 'hotel_sheraton',
            'email': 'compras@sheraton.cl',
            'password': 'demo2024',
            'first_name': 'Hotel',
            'last_name': 'Sheraton',
            'cliente_data': {
                'nombre_empresa': 'Hotel Sheraton Santiago',
                'rut': '76111111-1',
                'tipo_cliente': 'HORECA',
                'nombre_contacto': 'Chef Ana María Rodríguez',
                'telefono': '+56221234567',
                'email': 'compras@sheraton.cl',
                'direccion': 'Av. Santa María 1742',
                'ciudad': 'Santiago',
                'region': 'Metropolitana',
                'frecuencia_pedidos': 'Diario',
                'permite_entregas_flash': True,
            }
        },
        {
            'username': 'rest_osaka',
            'email': 'osaka@restaurante.cl',
            'password': 'demo2024',
            'first_name': 'Restaurante',
            'last_name': 'Osaka',
            'cliente_data': {
                'nombre_empresa': 'Restaurante Osaka',
                'rut': '76222222-2',
                'tipo_cliente': 'HORECA',
                'nombre_contacto': 'Juan Pablo Soto',
                'telefono': '+56223456789',
                'email': 'osaka@restaurante.cl',
                'direccion': 'Mall Costanera Center',
                'ciudad': 'Santiago',
                'region': 'Metropolitana',
                'frecuencia_pedidos': '5 veces por semana',
                'permite_entregas_flash': True,
            }
        },
        {
            'username': 'super_lider',
            'email': 'compras@lider.cl',
            'password': 'demo2024',
            'first_name': 'Supermercado',
            'last_name': 'Líder',
            'cliente_data': {
                'nombre_empresa': 'Supermercado Líder Express',
                'rut': '76333333-3',
                'tipo_cliente': 'RETAIL',
                'nombre_contacto': 'Gerente de Compras',
                'telefono': '+56234567890',
                'email': 'compras@lider.cl',
                'direccion': 'Av. Kennedy 9001',
                'ciudad': 'Las Condes',
                'region': 'Metropolitana',
                'frecuencia_pedidos': 'Lunes, Miércoles, Viernes',
            }
        },
        {
            'username': 'super_unimarc',
            'email': 'compras@unimarc.cl',
            'password': 'demo2024',
            'first_name': 'Supermercado',
            'last_name': 'Unimarc',
            'cliente_data': {
                'nombre_empresa': 'Unimarc Providencia',
                'rut': '76444444-4',
                'tipo_cliente': 'RETAIL',
                'nombre_contacto': 'Jefe de Frutas y Verduras',
                'telefono': '+56245678901',
                'email': 'compras@unimarc.cl',
                'direccion': 'Av. Providencia 2330',
                'ciudad': 'Providencia',
                'region': 'Metropolitana',
                'frecuencia_pedidos': 'Diario',
            }
        },
        {
            'username': 'hospital_clinica',
            'email': 'abastecimiento@clinica.cl',
            'password': 'demo2024',
            'first_name': 'Hospital',
            'last_name': 'Clínico',
            'cliente_data': {
                'nombre_empresa': 'Hospital Clínico Universidad de Chile',
                'rut': '76555555-5',
                'tipo_cliente': 'HOSPITAL',
                'nombre_contacto': 'Depto. de Abastecimiento',
                'telefono': '+56256789012',
                'email': 'abastecimiento@clinica.cl',
                'direccion': 'Santos Dumont 999',
                'ciudad': 'Independencia',
                'region': 'Metropolitana',
                'frecuencia_pedidos': 'Diario',
                'permite_entregas_flash': True,
                'requerimientos_especiales': 'Productos con certificación sanitaria',
            }
        },
        {
            'username': 'mcdonalds',
            'email': 'supply@mcdonalds.cl',
            'password': 'demo2024',
            'first_name': 'McDonalds',
            'last_name': 'Chile',
            'cliente_data': {
                'nombre_empresa': 'McDonalds Región Metropolitana',
                'rut': '76666666-6',
                'tipo_cliente': 'CADENA',
                'nombre_contacto': 'Supply Chain Manager',
                'telefono': '+56267890123',
                'email': 'supply@mcdonalds.cl',
                'direccion': 'Centro de Distribución Las Rejas',
                'ciudad': 'Estación Central',
                'region': 'Metropolitana',
                'frecuencia_pedidos': 'Diario',
                'formato_caja': 'Cajas estándar 10kg',
            }
        },
        {
            'username': 'particular_maria',
            'email': 'maria.lopez@email.com',
            'password': 'demo2024',
            'first_name': 'María',
            'last_name': 'López',
            'cliente_data': {
                'nombre_empresa': 'María López González',
                'rut': '18777777-7',
                'tipo_cliente': 'PARTICULAR',
                'nombre_contacto': 'María López',
                'telefono': '+56978901234',
                'email': 'maria.lopez@email.com',
                'direccion': 'Los Olivos 234',
                'ciudad': 'Ñuñoa',
                'region': 'Metropolitana',
                'frecuencia_pedidos': 'Semanal',
            }
        },
        {
            'username': 'particular_carlos',
            'email': 'carlos.ruiz@email.com',
            'password': 'demo2024',
            'first_name': 'Carlos',
            'last_name': 'Ruiz',
            'cliente_data': {
                'nombre_empresa': 'Carlos Ruiz Tapia',
                'rut': '19888888-8',
                'tipo_cliente': 'PARTICULAR',
                'nombre_contacto': 'Carlos Ruiz',
                'telefono': '+56989012345',
                'email': 'carlos.ruiz@email.com',
                'direccion': 'Los Aromos 567',
                'ciudad': 'Vitacura',
                'region': 'Metropolitana',
                'frecuencia_pedidos': 'Quincenal',
            }
        },
    ]

    clientes = []
    for data in clientes_data:
        try:
            user = User.objects.get(username=data['username'])
        except User.DoesNotExist:
            user = User.objects.create_user(
                username=data['username'],
                email=data['email'],
                first_name=data['first_name'],
                last_name=data['last_name'],
                password=data['password']
            )

        cliente, created = Cliente.objects.get_or_create(
            usuario=user,
            defaults=data['cliente_data']
        )
        clientes.append(cliente)
        if created:
            print(f"  ✓ {cliente.nombre_empresa}")

    print(f"  Total: {Cliente.objects.count()} clientes\n")
    return clientes


def crear_pedidos(clientes, productos):
    """Crear pedidos de prueba"""
    print("📋 Creando pedidos...")

    try:
        admin_user = User.objects.filter(is_staff=True).first()
        if not admin_user:
            admin_user = User.objects.first()
    except:
        admin_user = None

    estados = ['PENDIENTE', 'CONFIRMADO', 'EN_PREPARACION', 'ENTREGADO', 'CANCELADO']
    pedidos_creados = 0

    for cliente in clientes:
        num_pedidos = random.randint(3, 6)

        for _ in range(num_pedidos):
            dias_atras = random.randint(1, 60)
            fecha = timezone.now() - timedelta(days=dias_atras)

            if dias_atras > 15:
                estado = 'ENTREGADO'
            elif dias_atras > 7:
                estado = random.choice(['CONFIRMADO', 'EN_PREPARACION', 'ENTREGADO'])
            elif dias_atras > 3:
                estado = random.choice(['PENDIENTE', 'CONFIRMADO'])
            else:
                estado = 'PENDIENTE'

            with transaction.atomic():
                pedido = Pedido.objects.create(
                    cliente=cliente,
                    usuario=admin_user,
                    estado=estado,
                    observaciones=f'Pedido de prueba - {estado}'
                )
                pedido.fecha_creacion = fecha
                pedido.save()

                num_productos = random.randint(3, 8)
                productos_pedido = random.sample(productos, min(num_productos, len(productos)))

                for producto in productos_pedido:
                    cantidad = Decimal(str(random.uniform(1, 10))).quantize(Decimal('0.01'))
                    DetallePedido.objects.create(
                        pedido=pedido,
                        producto=producto,
                        cantidad=cantidad,
                        precio_unitario=producto.precio
                    )

                pedidos_creados += 1

    print(f"  Total: {Pedido.objects.count()} pedidos ({pedidos_creados} nuevos)\n")


def crear_movimientos_stock(productos):
    """Crear movimientos de stock"""
    print("📊 Creando movimientos de stock...")

    try:
        admin_user = User.objects.filter(is_staff=True).first()
        if not admin_user:
            admin_user = User.objects.first()
    except:
        admin_user = None

    tipos = ['ENTRADA', 'SALIDA', 'AJUSTE']
    movimientos_creados = 0

    for producto in random.sample(productos, min(25, len(productos))):
        for _ in range(random.randint(2, 4)):
            tipo = random.choice(tipos)
            cantidad = Decimal(str(random.uniform(5, 30))).quantize(Decimal('0.01'))
            stock_anterior = producto.stock_actual

            if tipo == 'ENTRADA':
                stock_nuevo = stock_anterior + cantidad
                obs = f'Entrada de mercadería - Lote #{random.randint(1000, 9999)}'
            elif tipo == 'SALIDA':
                stock_nuevo = max(Decimal('0'), stock_anterior - cantidad)
                obs = f'Salida por pedido - Despacho #{random.randint(100, 999)}'
            else:
                stock_nuevo = cantidad
                obs = f'Ajuste de inventario - Recuento físico'

            dias_atras = random.randint(1, 45)
            fecha = timezone.now() - timedelta(days=dias_atras)

            movimiento = MovimientoStock.objects.create(
                producto=producto,
                tipo=tipo,
                cantidad=cantidad,
                stock_anterior=stock_anterior,
                stock_nuevo=stock_nuevo,
                usuario=admin_user,
                observaciones=obs
            )
            movimiento.fecha = fecha
            movimiento.save()

            movimientos_creados += 1

    print(f"  Total: {MovimientoStock.objects.count()} movimientos ({movimientos_creados} nuevos)\n")


def crear_mermas(productos):
    """Crear mermas"""
    print("⚠️  Creando mermas...")

    try:
        admin_user = User.objects.filter(is_staff=True).first()
        if not admin_user:
            admin_user = User.objects.first()
    except:
        admin_user = None

    motivos = [
        ('VENCIMIENTO', 'Producto llegó a su fecha de vencimiento'),
        ('DAÑO', 'Daño durante manipulación en bodega'),
        ('RECHAZO_CLIENTE', 'Cliente rechazó por calidad no satisfactoria'),
        ('MAL_ALMACENAMIENTO', 'Temperatura inadecuada en cámara'),
        ('TRANSPORTE', 'Daño durante transporte desde proveedor'),
    ]

    mermas_creadas = 0

    for _ in range(random.randint(12, 18)):
        producto = random.choice(productos)
        motivo, descripcion_base = random.choice(motivos)
        cantidad = Decimal(str(random.uniform(0.5, 5))).quantize(Decimal('0.01'))

        dias_atras = random.randint(1, 30)
        fecha = timezone.now() - timedelta(days=dias_atras)

        merma = Merma.objects.create(
            producto=producto,
            cantidad=cantidad,
            motivo=motivo,
            descripcion=f'{descripcion_base} - {producto.nombre}',
            usuario=admin_user
        )
        merma.fecha = fecha
        merma.save()

        mermas_creadas += 1

    print(f"  Total: {Merma.objects.count()} mermas ({mermas_creadas} nuevas)\n")


def crear_alertas(productos):
    """Crear alertas"""
    print("🔔 Creando alertas...")

    alertas_creadas = 0

    for producto in productos:
        if producto.stock_bajo:
            alerta, created = Alerta.objects.get_or_create(
                tipo='STOCK_BAJO',
                producto=producto,
                defaults={
                    'mensaje': f'{producto.nombre} tiene stock bajo: {producto.stock_actual} {producto.get_unidad_display()}',
                    'activa': True,
                }
            )
            if created:
                alertas_creadas += 1

    for producto in productos:
        if producto.proximo_a_vencer:
            alerta_existente = Alerta.objects.filter(
                tipo='PROXIMO_VENCER',
                producto=producto,
                activa=True
            ).first()

            if not alerta_existente:
                Alerta.objects.create(
                    tipo='PROXIMO_VENCER',
                    producto=producto,
                    mensaje=f'{producto.nombre} vence en {producto.dias_para_vencer} días',
                    activa=True,
                )
                alertas_creadas += 1

    print(f"  Total: {Alerta.objects.count()} alertas ({alertas_creadas} nuevas)\n")


def mostrar_resumen():
    """Mostrar resumen de datos creados"""
    print("=" * 70)
    print("📊 RESUMEN DE DATOS EN LA BASE DE DATOS")
    print("=" * 70)
    print(f"  Proveedores:          {Proveedor.objects.count()}")
    print(f"  Categorías:           {Categoria.objects.count()}")
    print(f"  Productos:            {Producto.objects.count()}")
    print(f"  Tipos de Cliente:     {TipoCliente.objects.count()}")
    print(f"  Clientes:             {Cliente.objects.count()}")
    print(f"  Usuarios:             {User.objects.count()}")
    print(f"  Pedidos:              {Pedido.objects.count()}")
    print(f"  Detalles de Pedido:   {DetallePedido.objects.count()}")
    print(f"  Movimientos de Stock: {MovimientoStock.objects.count()}")
    print(f"  Mermas:               {Merma.objects.count()}")
    print(f"  Alertas:              {Alerta.objects.count()}")
    print("=" * 70)
    print()

    # Mostrar resumen de proveedores y sus productos
    print("📦 PROVEEDORES Y SUS PRODUCTOS:")
    print("-" * 70)
    for proveedor in Proveedor.objects.all()[:10]:
        productos_count = proveedor.productos.count()
        if productos_count > 0:
            productos_sample = ", ".join([p.nombre for p in proveedor.productos.all()[:3]])
            if productos_count > 3:
                productos_sample += f" y {productos_count - 3} más"
            print(f"  {proveedor.nombre}: {productos_count} productos")
            print(f"    → {productos_sample}")
    print()

    print("✅ Base de datos poblada exitosamente!")
    print()
    print("🔐 CREDENCIALES DE ACCESO:")
    print("  URL: http://127.0.0.1:8080/")
    print()
    print("  Clientes de prueba (password: demo2024):")
    print("  - hotel_sheraton")
    print("  - rest_osaka")
    print("  - super_lider")
    print("  - super_unimarc")
    print("  - hospital_clinica")
    print("  - mcdonalds")
    print("  - particular_maria")
    print("  - particular_carlos")
    print()
    print("  Panel Admin: http://127.0.0.1:8080/manage/")
    print("  Proveedores: http://127.0.0.1:8080/manage/proveedores/")
    print("=" * 70)


def main():
    """Función principal"""
    print("\n")
    print("=" * 70)
    print("🌱 BIOFRESCO - SISTEMA DE GESTIÓN DE INVENTARIO")
    print("=" * 70)
    print("   Poblando base de datos con datos de prueba completos...")
    print("=" * 70)
    print()

    if '--clean' in sys.argv:
        limpiar_base_datos()
    else:
        print("ℹ️  Para limpiar la base de datos primero, ejecuta: python poblar_todo.py --clean")
        print()

    proveedores = crear_proveedores()
    categorias = crear_categorias()
    productos = crear_productos(categorias, proveedores)
    tipos_cliente = crear_tipos_cliente()
    clientes = crear_clientes_usuarios()
    crear_pedidos(clientes, productos)
    crear_movimientos_stock(productos)
    crear_mermas(productos)
    crear_alertas(productos)

    mostrar_resumen()


if __name__ == '__main__':
    main()
