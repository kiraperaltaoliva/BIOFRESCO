"""
Script para limpiar la base de datos y crear datos de prueba completos.
Incluye pedidos en TODOS los estados para probar cada rol.

Ejecutar: python manage.py shell < reset_db.py
"""
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'biofresco_system.settings')
django.setup()

from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from decimal import Decimal
from users.models import UserProfile
from clients.models import Cliente
from inventory.models import Categoria, Producto, Proveedor, MovimientoStock, Merma, LoteDiario, Alerta
from orders.models import Pedido, DetallePedido, Camion

print("=" * 60)
print("LIMPIANDO BASE DE DATOS...")
print("=" * 60)

# Eliminar datos en orden correcto (por dependencias)
DetallePedido.objects.all().delete()
Pedido.objects.all().delete()
MovimientoStock.objects.all().delete()
Merma.objects.all().delete()
LoteDiario.objects.all().delete()
Alerta.objects.all().delete()
Producto.objects.all().delete()
Categoria.objects.all().delete()
Proveedor.objects.all().delete()
Camion.objects.all().delete()
Cliente.objects.all().delete()
UserProfile.objects.all().delete()
User.objects.filter(is_superuser=False).delete()

print("Base de datos limpiada.")

print("\n" + "=" * 60)
print("CREANDO USUARIOS CON CADA ROL...")
print("=" * 60)

# Crear superusuario si no existe
admin_user, created = User.objects.get_or_create(
    username='admin',
    defaults={
        'email': 'admin@biofresco.cl',
        'first_name': 'Administrador',
        'last_name': 'Sistema',
        'is_staff': True,
        'is_superuser': True,
    }
)
if created:
    admin_user.set_password('admin123')
    admin_user.save()
    print("Superusuario 'admin' creado")
else:
    admin_user.set_password('admin123')
    admin_user.save()
    print("Superusuario 'admin' actualizado")

# Crear perfil para admin si no existe
UserProfile.objects.get_or_create(
    user=admin_user,
    defaults={'rol': 'ADMIN', 'activo': True}
)

# Usuarios de prueba por rol
usuarios_data = [
    {'username': 'compras', 'first_name': 'Carlos', 'last_name': 'Compras', 'rol': 'COMPRAS'},
    {'username': 'bodeguero', 'first_name': 'Bruno', 'last_name': 'Bodega', 'rol': 'BODEGUERO'},
    {'username': 'operador', 'first_name': 'Oscar', 'last_name': 'Operaciones', 'rol': 'OPERADOR'},
    {'username': 'despacho', 'first_name': 'Diego', 'last_name': 'Despacho', 'rol': 'DESPACHO'},
]

for data in usuarios_data:
    user, created = User.objects.get_or_create(
        username=data['username'],
        defaults={
            'email': f"{data['username']}@biofresco.cl",
            'first_name': data['first_name'],
            'last_name': data['last_name']
        }
    )
    user.set_password('test123')
    user.save()

    UserProfile.objects.get_or_create(
        user=user,
        defaults={
            'rol': data['rol'],
            'telefono': '+56 9 1234 5678',
            'activo': True
        }
    )
    print(f"Usuario '{data['username']}' {'creado' if created else 'actualizado'} con rol {data['rol']}")

print("\n" + "=" * 60)
print("CREANDO PROVEEDORES...")
print("=" * 60)

proveedores_data = [
    {'nombre': 'Agricola del Sur', 'contacto': 'Juan Perez', 'telefono': '+56 9 8765 4321'},
    {'nombre': 'Frutas Frescas Ltda', 'contacto': 'Maria Lopez', 'telefono': '+56 9 7654 3210'},
    {'nombre': 'Verduras Premium SpA', 'contacto': 'Pedro Soto', 'telefono': '+56 9 6543 2109'},
]

proveedores = {}
for data in proveedores_data:
    prov = Proveedor.objects.create(**data, activo=True)
    proveedores[data['nombre']] = prov
    print(f"Proveedor '{data['nombre']}' creado")

print("\n" + "=" * 60)
print("CREANDO CATEGORIAS...")
print("=" * 60)

categorias_data = ['Frutas', 'Verduras', 'Hortalizas', 'Hierbas', 'Productos Flash']
categorias = {}
for nombre in categorias_data:
    cat = Categoria.objects.create(nombre=nombre)
    categorias[nombre] = cat
    print(f"Categoria '{nombre}' creada")

print("\n" + "=" * 60)
print("CREANDO PRODUCTOS...")
print("=" * 60)

# Productos inventariables
productos_inventariables = [
    {'nombre': 'Manzana Royal Gala', 'categoria': 'Frutas', 'precio': 1500, 'stock': 150, 'minimo': 30},
    {'nombre': 'Pera Packham', 'categoria': 'Frutas', 'precio': 1800, 'stock': 80, 'minimo': 20},
    {'nombre': 'Naranja de Jugo', 'categoria': 'Frutas', 'precio': 1200, 'stock': 200, 'minimo': 50},
    {'nombre': 'Platano Ecuatoriano', 'categoria': 'Frutas', 'precio': 1400, 'stock': 25, 'minimo': 40},
    {'nombre': 'Limon Pica', 'categoria': 'Frutas', 'precio': 2000, 'stock': 100, 'minimo': 25},
    {'nombre': 'Lechuga Costina', 'categoria': 'Verduras', 'precio': 800, 'stock': 60, 'minimo': 15},
    {'nombre': 'Tomate Larga Vida', 'categoria': 'Verduras', 'precio': 1600, 'stock': 120, 'minimo': 30},
    {'nombre': 'Zanahoria', 'categoria': 'Verduras', 'precio': 900, 'stock': 10, 'minimo': 25},
    {'nombre': 'Cebolla Blanca', 'categoria': 'Verduras', 'precio': 700, 'stock': 180, 'minimo': 40},
    {'nombre': 'Papa', 'categoria': 'Hortalizas', 'precio': 600, 'stock': 300, 'minimo': 80},
    {'nombre': 'Zapallo Italiano', 'categoria': 'Hortalizas', 'precio': 1100, 'stock': 50, 'minimo': 15},
    {'nombre': 'Pimenton Rojo', 'categoria': 'Hortalizas', 'precio': 2500, 'stock': 5, 'minimo': 20},
    {'nombre': 'Cilantro', 'categoria': 'Hierbas', 'precio': 500, 'stock': 40, 'minimo': 10},
    {'nombre': 'Perejil', 'categoria': 'Hierbas', 'precio': 500, 'stock': 35, 'minimo': 10},
    {'nombre': 'Albahaca', 'categoria': 'Hierbas', 'precio': 600, 'stock': 25, 'minimo': 8},
]

productos = {}
for data in productos_inventariables:
    prod = Producto.objects.create(
        nombre=data['nombre'],
        categoria=categorias[data['categoria']],
        proveedor=proveedores['Agricola del Sur'],
        tipo_producto='INVENTARIABLE',
        precio=Decimal(str(data['precio'])),
        stock_actual=Decimal(str(data['stock'])),
        stock_minimo=Decimal(str(data['minimo'])),
        unidad='KG',
        activo=True
    )
    productos[data['nombre']] = prod
    if data['stock'] <= data['minimo']:
        Alerta.objects.create(
            producto=prod,
            tipo='STOCK_BAJO',
            mensaje=f"Stock bajo: {prod.nombre} tiene {prod.stock_actual} {prod.unidad} (minimo: {prod.stock_minimo})",
            activa=True,
            vista=False
        )
    print(f"Producto '{data['nombre']}' creado - Stock: {data['stock']}")

# Productos flash (no inventariables)
productos_flash = [
    {'nombre': 'Frutilla Premium', 'categoria': 'Productos Flash', 'precio': 4500},
    {'nombre': 'Frambuesa', 'categoria': 'Productos Flash', 'precio': 6000},
    {'nombre': 'Arandanos', 'categoria': 'Productos Flash', 'precio': 5500},
    {'nombre': 'Choclo Fresco', 'categoria': 'Productos Flash', 'precio': 3000},
]

for data in productos_flash:
    prod = Producto.objects.create(
        nombre=data['nombre'],
        categoria=categorias[data['categoria']],
        proveedor=proveedores['Frutas Frescas Ltda'],
        tipo_producto='NO_INVENTARIABLE',
        precio=Decimal(str(data['precio'])),
        stock_actual=Decimal('0'),
        stock_minimo=Decimal('0'),
        unidad='KG',
        activo=True
    )
    productos[data['nombre']] = prod
    print(f"Producto Flash '{data['nombre']}' creado")

print("\n" + "=" * 60)
print("CREANDO LOTES DIARIOS (PRODUCTOS FLASH)...")
print("=" * 60)

hoy = timezone.now().date()
LoteDiario.objects.create(
    producto=productos['Frutilla Premium'],
    fecha=hoy,
    cantidad_adquirida=Decimal('50'),
    cantidad_vendida=Decimal('15'),
    activo=True
)
print("Lote de Frutilla Premium creado para hoy")

LoteDiario.objects.create(
    producto=productos['Arandanos'],
    fecha=hoy,
    cantidad_adquirida=Decimal('30'),
    cantidad_vendida=Decimal('5'),
    activo=True
)
print("Lote de Arandanos creado para hoy")

print("Frambuesa y Choclo sin lote hoy (pendientes para Compras)")

print("\n" + "=" * 60)
print("CREANDO CAMIONES...")
print("=" * 60)

camiones_data = [
    {'patente': 'ABCD-12', 'nombre': 'Camion Verde', 'conductor': 'Roberto Gonzalez', 'estado': 'DISPONIBLE'},
    {'patente': 'EFGH-34', 'nombre': 'Furgon Azul', 'conductor': 'Miguel Torres', 'estado': 'DISPONIBLE'},
    {'patente': 'IJKL-56', 'nombre': 'Camion Blanco', 'conductor': 'Andres Munoz', 'estado': 'EN_RUTA'},
    {'patente': 'MNOP-78', 'nombre': 'Furgon Rojo', 'conductor': 'Felipe Diaz', 'estado': 'MANTENCION'},
]

camiones = {}
for data in camiones_data:
    camion = Camion.objects.create(
        patente=data['patente'],
        nombre=data['nombre'],
        conductor=data['conductor'],
        telefono_conductor='+56 9 9999 8888',
        estado=data['estado'],
        activo=True
    )
    camiones[data['patente']] = camion
    print(f"Camion '{data['patente']}' - {data['nombre']} ({data['estado']})")

print("\n" + "=" * 60)
print("CREANDO CLIENTES...")
print("=" * 60)

clientes_data = [
    {'nombre_empresa': 'Restaurant El Buen Sabor', 'rut': '76.555.666-7', 'nombre_contacto': 'Ana Martinez', 'telefono': '+56 9 1111 2222', 'email': 'ana@buensabor.cl', 'direccion': 'Av. Principal 123', 'ciudad': 'Santiago', 'region': 'Metropolitana', 'tipo_cliente': 'HORECA'},
    {'nombre_empresa': 'Hotel Costa Azul', 'rut': '76.666.777-8', 'nombre_contacto': 'Luis Herrera', 'telefono': '+56 9 2222 3333', 'email': 'luis@costaazul.cl', 'direccion': 'Calle Mar 456', 'ciudad': 'Vina del Mar', 'region': 'Valparaiso', 'tipo_cliente': 'HORECA'},
    {'nombre_empresa': 'Supermercado Don Pedro', 'rut': '76.777.888-9', 'nombre_contacto': 'Carmen Silva', 'telefono': '+56 9 3333 4444', 'email': 'carmen@donpedro.cl', 'direccion': 'Av. Comercio 789', 'ciudad': 'Valparaiso', 'region': 'Valparaiso', 'tipo_cliente': 'RETAIL'},
    {'nombre_empresa': 'Cafeteria La Esquina', 'rut': '76.888.999-0', 'nombre_contacto': 'Jorge Rojas', 'telefono': '+56 9 4444 5555', 'email': 'jorge@laesquina.cl', 'direccion': 'Pasaje Central 321', 'ciudad': 'Santiago', 'region': 'Metropolitana', 'tipo_cliente': 'HORECA'},
    {'nombre_empresa': 'Catering Premium SpA', 'rut': '76.999.000-1', 'nombre_contacto': 'Patricia Vega', 'telefono': '+56 9 5555 6666', 'email': 'patricia@catering.cl', 'direccion': 'Av. Las Condes 999', 'ciudad': 'Santiago', 'region': 'Metropolitana', 'tipo_cliente': 'OTRO'},
    {'nombre_empresa': 'Verduleria El Campo', 'rut': '77.000.111-2', 'nombre_contacto': 'Ricardo Fuentes', 'telefono': '+56 9 6666 7777', 'email': 'ricardo@elcampo.cl', 'direccion': 'Feria Municipal Local 15', 'ciudad': 'Santiago', 'region': 'Metropolitana', 'tipo_cliente': 'RETAIL'},
]

clientes = {}
for data in clientes_data:
    cliente = Cliente.objects.create(**data, activo=True)
    clientes[data['nombre_empresa']] = cliente
    print(f"Cliente '{data['nombre_empresa']}' creado")

print("\n" + "=" * 60)
print("CREANDO PEDIDOS EN TODOS LOS ESTADOS...")
print("=" * 60)

def crear_pedido(cliente, estado, productos_pedido, fecha_offset=0, camion=None, orden=None):
    total_pedidos = Pedido.objects.count() + 1
    numero = f"PED-{timezone.now().strftime('%Y%m')}-{total_pedidos:04d}"
    fecha_pedido = timezone.now() - timedelta(days=fecha_offset)

    pedido = Pedido.objects.create(
        cliente=cliente,
        numero_pedido=numero,
        estado=estado,
        fecha_pedido=fecha_pedido,
        camion=camion,
        orden_entrega=orden
    )

    for prod_nombre, cantidad in productos_pedido:
        producto = productos[prod_nombre]
        DetallePedido.objects.create(
            pedido=pedido,
            producto=producto,
            cantidad=Decimal(str(cantidad)),
            precio_unitario=producto.precio
        )

    pedido.calcular_totales()

    if estado in ['APROBADO', 'EN_PREPARACION', 'LISTO', 'EN_DESPACHO', 'ENTREGADO']:
        pedido.fecha_aprobacion = fecha_pedido + timedelta(hours=2)
    if estado in ['EN_PREPARACION', 'LISTO', 'EN_DESPACHO', 'ENTREGADO']:
        pedido.fecha_inicio_preparacion = fecha_pedido + timedelta(hours=4)
    if estado in ['LISTO', 'EN_DESPACHO', 'ENTREGADO']:
        pedido.fecha_listo = fecha_pedido + timedelta(hours=6)
    if estado in ['EN_DESPACHO', 'ENTREGADO']:
        pedido.fecha_despacho = fecha_pedido + timedelta(hours=8)
    if estado == 'ENTREGADO':
        pedido.fecha_entrega_real = fecha_pedido + timedelta(hours=10)

    pedido.save()
    return pedido

# ========== PEDIDOS RECIBIDOS (para OPERADOR aprobar) ==========
print("\n--- Pedidos RECIBIDOS (pendientes de aprobar por OPERADOR) ---")

p1 = crear_pedido(
    clientes['Restaurant El Buen Sabor'],
    'RECIBIDO',
    [('Manzana Royal Gala', 20), ('Tomate Larga Vida', 15), ('Lechuga Costina', 10)],
    fecha_offset=0
)
print(f"Pedido {p1.numero_pedido} - RECIBIDO - Restaurant El Buen Sabor")

p2 = crear_pedido(
    clientes['Hotel Costa Azul'],
    'RECIBIDO',
    [('Naranja de Jugo', 30), ('Pera Packham', 15), ('Cilantro', 5)],
    fecha_offset=0
)
print(f"Pedido {p2.numero_pedido} - RECIBIDO - Hotel Costa Azul")

p3 = crear_pedido(
    clientes['Cafeteria La Esquina'],
    'RECIBIDO',
    [('Platano Ecuatoriano', 10), ('Limon Pica', 8)],
    fecha_offset=1
)
print(f"Pedido {p3.numero_pedido} - RECIBIDO - Cafeteria La Esquina")

# ========== PEDIDOS APROBADOS (para DESPACHO iniciar preparacion) ==========
print("\n--- Pedidos APROBADOS (pendientes de preparar por DESPACHO) ---")

p4 = crear_pedido(
    clientes['Supermercado Don Pedro'],
    'APROBADO',
    [('Papa', 50), ('Cebolla Blanca', 30), ('Zanahoria', 10)],
    fecha_offset=1
)
print(f"Pedido {p4.numero_pedido} - APROBADO - Supermercado Don Pedro")

p5 = crear_pedido(
    clientes['Catering Premium SpA'],
    'APROBADO',
    [('Pimenton Rojo', 5), ('Zapallo Italiano', 15), ('Albahaca', 5)],
    fecha_offset=1
)
print(f"Pedido {p5.numero_pedido} - APROBADO - Catering Premium SpA")

# ========== PEDIDOS EN PREPARACION (para DESPACHO marcar listos) ==========
print("\n--- Pedidos EN_PREPARACION (para marcar como listos por DESPACHO) ---")

p6 = crear_pedido(
    clientes['Restaurant El Buen Sabor'],
    'EN_PREPARACION',
    [('Tomate Larga Vida', 25), ('Cebolla Blanca', 15), ('Perejil', 3)],
    fecha_offset=2
)
print(f"Pedido {p6.numero_pedido} - EN_PREPARACION - Restaurant El Buen Sabor")

p7 = crear_pedido(
    clientes['Verduleria El Campo'],
    'EN_PREPARACION',
    [('Manzana Royal Gala', 40), ('Naranja de Jugo', 35), ('Platano Ecuatoriano', 10)],
    fecha_offset=2
)
print(f"Pedido {p7.numero_pedido} - EN_PREPARACION - Verduleria El Campo")

# ========== PEDIDOS LISTOS (para DESPACHO asignar camion) ==========
print("\n--- Pedidos LISTOS (para asignar camion por DESPACHO) ---")

p8 = crear_pedido(
    clientes['Hotel Costa Azul'],
    'LISTO',
    [('Lechuga Costina', 20), ('Tomate Larga Vida', 30), ('Cilantro', 8)],
    fecha_offset=2
)
print(f"Pedido {p8.numero_pedido} - LISTO - Hotel Costa Azul")

p9 = crear_pedido(
    clientes['Cafeteria La Esquina'],
    'LISTO',
    [('Limon Pica', 15), ('Naranja de Jugo', 20)],
    fecha_offset=3
)
print(f"Pedido {p9.numero_pedido} - LISTO - Cafeteria La Esquina")

p10 = crear_pedido(
    clientes['Supermercado Don Pedro'],
    'LISTO',
    [('Papa', 80), ('Zanahoria', 5), ('Cebolla Blanca', 40)],
    fecha_offset=3
)
print(f"Pedido {p10.numero_pedido} - LISTO - Supermercado Don Pedro")

# ========== PEDIDOS EN DESPACHO (para DESPACHO marcar entregados) ==========
print("\n--- Pedidos EN_DESPACHO (para marcar entregados por DESPACHO) ---")

p11 = crear_pedido(
    clientes['Catering Premium SpA'],
    'EN_DESPACHO',
    [('Manzana Royal Gala', 30), ('Pera Packham', 20), ('Albahaca', 10)],
    fecha_offset=3,
    camion=camiones['IJKL-56'],
    orden=1
)
print(f"Pedido {p11.numero_pedido} - EN_DESPACHO - Catering Premium SpA (Camion IJKL-56)")

p12 = crear_pedido(
    clientes['Restaurant El Buen Sabor'],
    'EN_DESPACHO',
    [('Tomate Larga Vida', 20), ('Lechuga Costina', 15)],
    fecha_offset=3,
    camion=camiones['IJKL-56'],
    orden=2
)
print(f"Pedido {p12.numero_pedido} - EN_DESPACHO - Restaurant El Buen Sabor (Camion IJKL-56)")

# ========== PEDIDOS ENTREGADOS (historico) ==========
print("\n--- Pedidos ENTREGADOS (historico) ---")

p13 = crear_pedido(
    clientes['Verduleria El Campo'],
    'ENTREGADO',
    [('Cebolla Blanca', 50), ('Papa', 60), ('Zanahoria', 5)],
    fecha_offset=5
)
print(f"Pedido {p13.numero_pedido} - ENTREGADO - Verduleria El Campo")

p14 = crear_pedido(
    clientes['Hotel Costa Azul'],
    'ENTREGADO',
    [('Naranja de Jugo', 40), ('Limon Pica', 20)],
    fecha_offset=7
)
print(f"Pedido {p14.numero_pedido} - ENTREGADO - Hotel Costa Azul")

# ========== PEDIDO CANCELADO (historico) ==========
print("\n--- Pedido CANCELADO (historico) ---")

p15 = crear_pedido(
    clientes['Cafeteria La Esquina'],
    'CANCELADO',
    [('Pimenton Rojo', 2)],
    fecha_offset=4
)
p15.motivo_rechazo = "Cliente solicito cancelacion por cambio de proveedor"
p15.save()
print(f"Pedido {p15.numero_pedido} - CANCELADO - Cafeteria La Esquina")

print("\n" + "=" * 60)
print("CREANDO MERMAS DE PRUEBA...")
print("=" * 60)

mermas_data = [
    {'producto': 'Tomate Larga Vida', 'cantidad': 5, 'motivo': 'VENCIMIENTO'},
    {'producto': 'Lechuga Costina', 'cantidad': 3, 'motivo': 'DAÑO'},
    {'producto': 'Platano Ecuatoriano', 'cantidad': 8, 'motivo': 'VENCIMIENTO'},
]

for data in mermas_data:
    prod = productos[data['producto']]
    Merma.objects.create(
        producto=prod,
        cantidad=Decimal(str(data['cantidad'])),
        motivo=data['motivo'],
        descripcion=f"Merma registrada - {data['motivo']}"
    )
    print(f"Merma: {data['cantidad']} kg de {data['producto']} ({data['motivo']})")

print("\n" + "=" * 60)
print("CREANDO MOVIMIENTOS DE STOCK...")
print("=" * 60)

movimientos = [
    {'producto': 'Manzana Royal Gala', 'tipo': 'ENTRADA', 'cantidad': 50},
    {'producto': 'Tomate Larga Vida', 'tipo': 'ENTRADA', 'cantidad': 30},
    {'producto': 'Papa', 'tipo': 'ENTRADA', 'cantidad': 100},
]

for data in movimientos:
    prod = productos[data['producto']]
    MovimientoStock.objects.create(
        producto=prod,
        tipo=data['tipo'],
        cantidad=Decimal(str(data['cantidad'])),
        stock_anterior=prod.stock_actual - Decimal(str(data['cantidad'])),
        stock_nuevo=prod.stock_actual,
        observaciones=f"Ingreso de mercaderia"
    )
    print(f"Movimiento: +{data['cantidad']} kg de {data['producto']}")

print("\n" + "=" * 60)
print("RESUMEN DE DATOS CREADOS")
print("=" * 60)

print(f"""
USUARIOS:
- admin / admin123 (Administrador - acceso total)
- compras / test123 (Encargado de Compras)
- bodeguero / test123 (Bodeguero)
- operador / test123 (Operador de Pedidos)
- despacho / test123 (Preparador/Despacho)

PRODUCTOS:
- {Producto.objects.filter(tipo_producto='INVENTARIABLE').count()} productos inventariables
- {Producto.objects.filter(tipo_producto='NO_INVENTARIABLE').count()} productos flash
- {Alerta.objects.filter(tipo='STOCK_BAJO', activa=True).count()} alertas de stock bajo

PEDIDOS POR ESTADO:
- RECIBIDO: {Pedido.objects.filter(estado='RECIBIDO').count()} (para OPERADOR aprobar)
- APROBADO: {Pedido.objects.filter(estado='APROBADO').count()} (para DESPACHO preparar)
- EN_PREPARACION: {Pedido.objects.filter(estado='EN_PREPARACION').count()} (para DESPACHO marcar listos)
- LISTO: {Pedido.objects.filter(estado='LISTO').count()} (para DESPACHO asignar camion)
- EN_DESPACHO: {Pedido.objects.filter(estado='EN_DESPACHO').count()} (para DESPACHO marcar entregados)
- ENTREGADO: {Pedido.objects.filter(estado='ENTREGADO').count()} (historico)
- CANCELADO: {Pedido.objects.filter(estado='CANCELADO').count()} (historico)

CAMIONES:
- DISPONIBLE: {Camion.objects.filter(estado='DISPONIBLE').count()}
- EN_RUTA: {Camion.objects.filter(estado='EN_RUTA').count()}
- MANTENCION: {Camion.objects.filter(estado='MANTENCION').count()}

CLIENTES: {Cliente.objects.count()}
PROVEEDORES: {Proveedor.objects.count()}
CATEGORIAS: {Categoria.objects.count()}
MERMAS: {Merma.objects.count()}
LOTES DIARIOS: {LoteDiario.objects.count()}
""")

print("=" * 60)
print("BASE DE DATOS LISTA PARA PRUEBAS!")
print("=" * 60)
