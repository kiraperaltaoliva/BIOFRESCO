from django.urls import path
from . import views

urlpatterns = [
    path('', views.tienda, name='tienda'),
    path('carrito/', views.ver_carrito, name='ver_carrito'),
    path('agregar/<int:producto_id>/', views.agregar_al_carrito, name='agregar_al_carrito'),
    path('eliminar/<int:item_id>/', views.eliminar_del_carrito, name='eliminar_del_carrito'),
    path('actualizar/<int:item_id>/', views.actualizar_carrito, name='actualizar_carrito'),
    path('finalizar/', views.finalizar_compra, name='finalizar_compra'),
    path('mis-pedidos/', views.mis_pedidos, name='mis_pedidos'),
]
