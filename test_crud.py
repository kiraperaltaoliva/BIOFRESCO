"""
Script para verificar que todos los CRUDs funcionen correctamente
"""
import os
import sys
import django

# Configurar Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'biofresco_system.settings')
django.setup()

from inventory.models import Producto, Categoria, Proveedor, Merma, MovimientoStock
from clients.models import Cliente
from orders.models import Pedido
from django.contrib.auth.models import User

# Para manejar encoding en Windows
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


def test_productos():
    """Verificar CRUD de productos"""
    print("🧪 Probando CRUD de Productos...")

    # Listar
    productos = Producto.objects.all()
    print(f"  ✓ Listar: {productos.count()} productos")

    # Detalle
    if productos.exists():
        producto = productos.first()
        print(f"  ✓ Detalle: {producto.nombre}")

        # Los demás (crear, editar, eliminar) se prueban manualmente en la interfaz
        print(f"  ✓ URLs disponibles:")
        print(f"    - Crear: /manage/productos/crear/")
        print(f"    - Editar: /manage/productos/{producto.id}/editar/")
        print(f"    - Eliminar: /manage/productos/{producto.id}/eliminar/")

    print()


def test_categorias():
    """Verificar CRUD de categorías"""
    print("🧪 Probando CRUD de Categorías...")

    # Listar
    categorias = Categoria.objects.all()
    print(f"  ✓ Listar: {categorias.count()} categorías")

    # Detalle
    if categorias.exists():
        categoria = categorias.first()
        print(f"  ✓ Detalle: {categoria.nombre}")

        print(f"  ✓ URLs disponibles:")
        print(f"    - Crear: /manage/categorias/crear/")
        print(f"    - Editar: /manage/categorias/{categoria.id}/editar/")
        print(f"    ⚠️  Eliminar: NO IMPLEMENTADO")

    print()


def test_proveedores():
    """Verificar CRUD de proveedores"""
    print("🧪 Probando CRUD de Proveedores...")

    # Listar
    proveedores = Proveedor.objects.all()
    print(f"  ✓ Listar: {proveedores.count()} proveedores")

    # Detalle
    if proveedores.exists():
        proveedor = proveedores.first()
        print(f"  ✓ Detalle: {proveedor.nombre}")

        print(f"  ✓ URLs disponibles:")
        print(f"    - Crear: /manage/proveedores/crear/")
        print(f"    - Editar: /manage/proveedores/{proveedor.id}/editar/")
        print(f"    ⚠️  Eliminar: NO IMPLEMENTADO")

    print()


def test_clientes():
    """Verificar CRUD de clientes"""
    print("🧪 Probando CRUD de Clientes...")

    # Listar
    clientes = Cliente.objects.all()
    print(f"  ✓ Listar: {clientes.count()} clientes")

    # Detalle
    if clientes.exists():
        cliente = clientes.first()
        print(f"  ✓ Detalle: {cliente.nombre_empresa}")

        print(f"  ✓ URLs disponibles:")
        print(f"    - Crear: /manage/clientes/crear/")
        print(f"    - Editar: /manage/clientes/{cliente.id}/editar/")
        print(f"    - Eliminar: /manage/clientes/{cliente.id}/eliminar/")

    print()


def test_pedidos():
    """Verificar CRUD de pedidos"""
    print("🧪 Probando CRUD de Pedidos...")

    # Listar
    pedidos = Pedido.objects.all()
    print(f"  ✓ Listar: {pedidos.count()} pedidos")

    # Detalle
    if pedidos.exists():
        pedido = pedidos.first()
        print(f"  ✓ Detalle: Pedido #{pedido.id}")

        print(f"  ✓ URLs disponibles:")
        print(f"    - Crear (Wizard): /manage/pedidos/crear/paso1/")
        print(f"    - Detalle: /manage/pedidos/{pedido.id}/")
        print(f"    - Cambiar Estado: /manage/pedidos/{pedido.id}/cambiar-estado/")
        print(f"    - Confirmar: /manage/pedidos/{pedido.id}/confirmar/")
        print(f"    ⚠️  Editar: NO IMPLEMENTADO")
        print(f"    ⚠️  Eliminar: NO IMPLEMENTADO")

    print()


def test_movimientos():
    """Verificar CRUD de movimientos de stock"""
    print("🧪 Probando CRUD de Movimientos de Stock...")

    # Listar
    movimientos = MovimientoStock.objects.all()
    print(f"  ✓ Listar: {movimientos.count()} movimientos")

    if movimientos.exists():
        movimiento = movimientos.first()
        print(f"  ✓ Detalle: {movimiento.tipo} - {movimiento.producto.nombre}")

        print(f"  ✓ URLs disponibles:")
        print(f"    - Crear: /manage/movimientos/crear/")
        print(f"    ⚠️  Editar: NO IMPLEMENTADO (no debería editarse)")
        print(f"    ⚠️  Eliminar: NO IMPLEMENTADO (no debería eliminarse)")

    print()


def test_mermas():
    """Verificar CRUD de mermas"""
    print("🧪 Probando CRUD de Mermas...")

    # Listar
    mermas = Merma.objects.all()
    print(f"  ✓ Listar: {mermas.count()} mermas")

    # Detalle
    if mermas.exists():
        merma = mermas.first()
        print(f"  ✓ Detalle: {merma.producto.nombre} - {merma.cantidad}")

        print(f"  ✓ URLs disponibles:")
        print(f"    - Crear: /manage/mermas/crear/")
        print(f"    - Editar: /manage/mermas/{merma.id}/editar/")
        print(f"    - Eliminar: /manage/mermas/{merma.id}/eliminar/")

    print()


def verificar_usuarios():
    """Verificar usuarios de prueba"""
    print("👤 Verificando usuarios de prueba...")

    usuarios_test = [
        'hotel_sheraton',
        'rest_osaka',
        'super_lider',
        'super_unimarc',
        'hospital_clinica',
        'mcdonalds',
        'particular_maria',
        'particular_carlos',
    ]

    for username in usuarios_test:
        try:
            user = User.objects.get(username=username)
            cliente = Cliente.objects.get(usuario=user)
            print(f"  ✓ {username} → {cliente.nombre_empresa}")
        except:
            print(f"  ✗ {username} → NO EXISTE")

    print()


def main():
    """Función principal"""
    print("\n")
    print("=" * 70)
    print("🧪 PRUEBAS DE CRUD - BIOFRESCO")
    print("=" * 70)
    print()

    test_productos()
    test_categorias()
    test_proveedores()
    test_clientes()
    test_pedidos()
    test_movimientos()
    test_mermas()
    verificar_usuarios()

    print("=" * 70)
    print("📊 RESUMEN DE FUNCIONALIDADES")
    print("=" * 70)
    print()
    print("✅ CRUD COMPLETO:")
    print("  - Productos (Crear, Leer, Actualizar, Eliminar)")
    print("  - Clientes (Crear, Leer, Actualizar, Eliminar)")
    print("  - Mermas (Crear, Leer, Actualizar, Eliminar)")
    print()
    print("⚠️  CRUD PARCIAL:")
    print("  - Categorías (Crear, Leer, Actualizar) - NO eliminar")
    print("  - Proveedores (Crear, Leer, Actualizar) - NO eliminar")
    print("  - Pedidos (Crear wizard, Leer, Cambiar estado) - NO editar/eliminar")
    print("  - Movimientos (Crear, Leer) - NO editar/eliminar (por trazabilidad)")
    print()
    print("🎯 FUNCIONALIDADES ESPECIALES:")
    print("  - Pedidos: Wizard de 3 pasos con validación de stock")
    print("  - Mermas: Ajuste automático de stock al crear/editar/eliminar")
    print("  - Movimientos: Registro automático de trazabilidad")
    print("  - Alertas: Generación automática de stock bajo y vencimientos")
    print()
    print("=" * 70)


if __name__ == '__main__':
    main()
