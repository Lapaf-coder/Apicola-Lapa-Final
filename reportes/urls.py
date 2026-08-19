from django.urls import path
from . import views

urlpatterns = [

    path('', views.reporte_general, name='reporte_general'),

    path('produccion/csv/', views.exportar_produccion_csv, name='exportar_produccion_csv'),

    path('ventas/csv/', views.exportar_ventas_csv, name='exportar_ventas_csv'),

]
