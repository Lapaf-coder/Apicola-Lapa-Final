from django.urls import path
from . import views

urlpatterns = [

    path('', views.lista_ventas, name='lista_ventas'),

    path('nueva/', views.crear_venta, name='crear_venta'),

    path('<int:pk>/anular/', views.anular_venta, name='anular_venta'),

]
