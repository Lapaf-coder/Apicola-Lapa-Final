from django.urls import path
from . import views

urlpatterns = [

    path(
        '',
        views.lista_colmenas,
        name='lista_colmenas'
    ),

    path(
        'nueva/',
        views.crear_colmena,
        name='crear_colmena'
    ),

    path(
        '<int:pk>/editar/',
        views.editar_colmena,
        name='editar_colmena'
    ),

    path(
        '<int:pk>/baja/',
        views.eliminar_colmena,
        name='eliminar_colmena'
    ),

]
