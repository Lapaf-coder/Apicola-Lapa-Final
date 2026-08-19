from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required

from .models import Colmena
from accounts.models import Usuario


@login_required
def lista_colmenas(request):
    """
    Administrador y Vendedor ven todas las colmenas.
    El Apicultor solo ve las colmenas que tiene asignadas.
    """

    if request.user.rol_efectivo == 'Apicultor':
        colmenas = Colmena.objects.filter(
            apicultor=request.user
        )
    else:
        colmenas = Colmena.objects.all()

    return render(
        request,
        'colmenas/lista.html',
        {
            'colmenas': colmenas
        }
    )


@login_required
def crear_colmena(request):
    """
    Solo el Administrador puede crear colmenas.
    """

    if request.user.rol_efectivo != 'Administrador':
        return redirect('lista_colmenas')

    if request.method == 'POST':

        Colmena.objects.create(
            codigo=request.POST['codigo'],
            ubicacion=request.POST['ubicacion'],
            fecha_instalacion=request.POST['fecha_instalacion'],
            tipo=request.POST['tipo'],
            cantidad_colmenas=request.POST['cantidad_colmenas'],
            estado=request.POST['estado'],
            apicultor_id=request.POST.get('apicultor') or None,
        )

        return redirect('lista_colmenas')

    apicultores = Usuario.objects.filter(
        rol='Apicultor',
        is_active=True
    )

    return render(
        request,
        'colmenas/form.html',
        {
            'apicultores': apicultores
        }
    )


@login_required
def editar_colmena(request, pk):
    """
    Solo el Administrador puede editar colmenas.
    """

    if request.user.rol_efectivo != 'Administrador':
        return redirect('lista_colmenas')

    colmena = get_object_or_404(
        Colmena,
        pk=pk
    )

    if request.method == 'POST':

        colmena.codigo = request.POST['codigo']
        colmena.ubicacion = request.POST['ubicacion']
        colmena.fecha_instalacion = request.POST['fecha_instalacion']
        colmena.tipo = request.POST['tipo']
        colmena.cantidad_colmenas = request.POST['cantidad_colmenas']
        colmena.estado = request.POST['estado']
        colmena.apicultor_id = request.POST.get('apicultor') or None

        colmena.save()

        return redirect('lista_colmenas')

    apicultores = Usuario.objects.filter(
        rol='Apicultor',
        is_active=True
    )

    return render(
        request,
        'colmenas/form.html',
        {
            'colmena': colmena,
            'apicultores': apicultores,
        }
    )


@login_required
def eliminar_colmena(request, pk):
    """
    Solo el Administrador puede dar de baja una colmena.

    No se elimina físicamente.
    El estado cambia a Inactiva.
    """

    if request.user.rol_efectivo != 'Administrador':
        return redirect('lista_colmenas')

    colmena = get_object_or_404(
        Colmena,
        pk=pk
    )

    if request.method == 'POST':

        colmena.estado = 'Inactiva'

        colmena.save(
            update_fields=['estado']
        )

        return redirect('lista_colmenas')

    return render(
        request,
        'colmenas/confirm_delete.html',
        {
            'colmena': colmena
        }
    )