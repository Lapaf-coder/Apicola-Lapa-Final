from django.urls import path
from . import views


urlpatterns = [

    # LISTA DE INVENTARIO
    path(
        '',
        views.lista_insumos,
        name='lista_insumos'
    ),

    # CREAR INSUMO
    path(
        'nuevo/',
        views.crear_insumo,
        name='crear_insumo'
    ),

    # EDITAR INSUMO
    path(
        '<int:pk>/editar/',
        views.editar_insumo,
        name='editar_insumo'
    ),

    # DAR DE BAJA
    path(
        '<int:pk>/eliminar/',
        views.eliminar_insumo,
        name='eliminar_insumo'
    ),

    # REACTIVAR
    path(
        'reactivar/<int:pk>/',
        views.reactivar_insumo,
        name='reactivar_insumo'
    ),

    # REGISTRAR ENTRADA O SALIDA
    path(
        '<int:pk>/movimiento/',
        views.registrar_movimiento,
        name='registrar_movimiento'
    ),

    # HISTORIAL DE MOVIMIENTOS
    path(
        'movimientos/',
        views.historial_movimientos,
        name='historial_movimientos'
    ),
]