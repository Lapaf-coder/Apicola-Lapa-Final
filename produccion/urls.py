from django.urls import path
from . import views

urlpatterns = [

    path(
        '',
        views.lista_produccion,
        name='lista_produccion'
    ),

    path(
        'nueva/',
        views.crear_produccion,
        name='crear_produccion'
    ),

    path(
        '<int:pk>/editar/',
        views.editar_produccion,
        name='editar_produccion'
    ),

    path(
        '<int:pk>/anular/',
        views.anular_produccion,
        name='anular_produccion'
    ),

]
