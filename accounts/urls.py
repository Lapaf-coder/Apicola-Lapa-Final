from django.urls import path
from . import views


urlpatterns = [

    path(
        '',
        views.login_usuario,
        name='login'
    ),

    path(
        'dashboard/',
        views.dashboard,
        name='dashboard'
    ),

    path(
        'logout/',
        views.cerrar_sesion,
        name='logout'
    ),

    path(
        'usuarios/',
        views.usuario_list,
        name='usuario_list'
    ),

    path(
        'usuarios/nuevo/',
        views.usuario_create,
        name='usuario_create'
    ),

    path(
        'usuarios/editar/<int:id>/',
        views.usuario_edit,
        name='usuario_edit'
    ),

    path(
        'usuarios/estado/<int:id>/',
        views.usuario_estado,
        name='usuario_estado'
    ),

]