from django.contrib import admin
from .models import Produccion


@admin.register(Produccion)
class ProduccionAdmin(admin.ModelAdmin):
    list_display = ['colmena', 'producto', 'cantidad', 'fecha', 'estado']
    list_filter = ['producto', 'estado']
    search_fields = ['colmena__codigo']
