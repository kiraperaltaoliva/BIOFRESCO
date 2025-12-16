"""
Script para limpiar productos duplicados y asegurar que todos tengan imágenes
"""
import os
import sys
import django

# Configurar Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'biofresco_system.settings')
django.setup()

from inventory.models import Producto, MovimientoStock
from orders.models import DetallePedido

def limpiar_duplicados():
    """Elimina productos duplicados manteniendo el que tenga más datos"""

    duplicados = [
        # (mantener_id, eliminar_ids, nombre)
        (6, [14], "Espinaca"),  # Mantener Espinaca original, eliminar Espinaca Fresca
        (4, [24], "Frutilla"),  # Mantener Frutilla, eliminar Frutilla Orgánica
        (10, [18], "Pepino"),   # Mantener Pepino original, eliminar Pepino Ensalada
        (8, [19], "Pimentón Rojo"),  # Mantener Pimentón Rojo, eliminar Pimiento Rojo
        (9, [20], "Zapallito Italiano"),  # Mantener Zapallito, eliminar Zapallo
    ]

    for mantener_id, eliminar_ids, nombre in duplicados:
        try:
            producto_mantener = Producto.objects.get(id=mantener_id)

            for eliminar_id in eliminar_ids:
                try:
                    producto_eliminar = Producto.objects.get(id=eliminar_id)

                    # Transferir referencias de DetallePedido
                    DetallePedido.objects.filter(producto=producto_eliminar).update(producto=producto_mantener)

                    # Transferir referencias de MovimientoStock
                    MovimientoStock.objects.filter(producto=producto_eliminar).update(producto=producto_mantener)

                    # Sumar stock si es necesario
                    if producto_eliminar.stock_actual > 0:
                        producto_mantener.stock_actual += producto_eliminar.stock_actual
                        producto_mantener.save()

                    producto_eliminar.delete()
                    print(f"✓ Eliminado: {producto_eliminar.nombre} (ID: {eliminar_id})")

                except Producto.DoesNotExist:
                    print(f"✗ Producto ID {eliminar_id} no existe")

        except Producto.DoesNotExist:
            print(f"✗ Producto a mantener ID {mantener_id} no existe")

    print(f"\nTotal productos después de limpieza: {Producto.objects.count()}")

if __name__ == '__main__':
    if sys.platform == 'win32':
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

    print("=== Limpiando productos duplicados ===\n")
    limpiar_duplicados()
    print("\n=== Limpieza completada ===")
