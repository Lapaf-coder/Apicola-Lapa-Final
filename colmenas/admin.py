from django.contrib import admin
from .models import Colmena


@admin.register(Colmena)
class ColmenaAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'ubicacion', 'tipo', 'cantidad_colmenas', 'estado', 'apicultor']
    list_filter = ['estado', 'tipo']
    search_fields = ['codigo', 'ubicacion']
