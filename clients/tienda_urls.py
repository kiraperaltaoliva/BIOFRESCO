"""URLs para la tienda de clientes"""
from django.urls import path
from . import views

urlpatterns = [
    # Catalogo
    path('', views.tienda, name='tienda'),

    # Carrito
    path('carrito/', views.ver_carrito, name='ver_carrito'),
    path('carrito/agregar/<int:producto_id>/', views.agregar_al_carrito, name='agregar_al_carrito'),
    path('carrito/eliminar/<int:item_id>/', views.eliminar_del_carrito, name='eliminar_del_carrito'),
    path('carrito/actualizar/<int:item_id>/', views.actualizar_carrito, name='actualizar_carrito'),

    # Checkout
    path('checkout/', views.finalizar_compra, name='finalizar_compra'),

    # Pedidos
    path('mis-pedidos/', views.mis_pedidos, name='mis_pedidos'),
]
