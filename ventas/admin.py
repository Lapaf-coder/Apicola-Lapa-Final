from django.contrib import admin
from .models import Venta


@admin.register(Venta)
class VentaAdmin(admin.ModelAdmin):
    list_display = ['producto', 'cliente', 'cantidad', 'precio_unitario', 'fecha', 'vendedor', 'estado']
    list_filter = ['estado', 'producto']
    search_fields = ['cliente', 'vendedor__username']
