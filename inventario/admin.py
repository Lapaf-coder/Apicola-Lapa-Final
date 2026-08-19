from django.contrib import admin

from .models import Insumo, MovimientoInventario


@admin.register(Insumo)
class InsumoAdmin(admin.ModelAdmin):

    list_display = [
        'nombre',
        'categoria',
        'cantidad',
        'unidad_medida',
        'stock_minimo',
        'estado',
    ]

    list_filter = [
        'categoria',
        'estado',
    ]

    search_fields = [
        'nombre',
    ]


@admin.register(MovimientoInventario)
class MovimientoInventarioAdmin(admin.ModelAdmin):

    list_display = [
        'insumo',
        'tipo',
        'cantidad',
        'motivo',
        'usuario',
        'fecha',
    ]

    list_filter = [
        'tipo',
        'fecha',
    ]

    search_fields = [
        'insumo__nombre',
        'motivo',
        'usuario__username',
    ]

    ordering = [
        '-fecha',
    ]