from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError

from .models import Produccion
from colmenas.models import Colmena


@login_required
def lista_produccion(request):
    """
    Administrador y Vendedor ven toda la producción.

    El Apicultor solo ve la producción
    correspondiente a sus propias colmenas.
    """

    if request.user.rol_efectivo == 'Apicultor':

        producciones = Produccion.objects.filter(
            colmena__apicultor=request.user
        )

    else:

        producciones = Produccion.objects.all()

    return render(
        request,
        'produccion/lista.html',
        {
            'producciones': producciones
        }
    )


@login_required
def crear_produccion(request):
    """
    Administrador y Apicultor pueden registrar producción.

    El Apicultor únicamente puede registrar
    producción de sus propias colmenas.

    El Vendedor solamente consulta.
    """

    if request.user.rol_efectivo == 'Vendedor':
        return redirect('lista_produccion')

    # Determinamos qué colmenas puede utilizar el usuario.
    if request.user.rol_efectivo == 'Apicultor':

        colmenas = Colmena.objects.filter(
            apicultor=request.user,
            estado='Activa'
        )

    else:

        colmenas = Colmena.objects.filter(
            estado='Activa'
        )

    if request.method == 'POST':

        # Validamos que la colmena enviada por POST
        # realmente sea una colmena permitida para el usuario.
        colmena = get_object_or_404(
            colmenas,
            pk=request.POST['colmena']
        )

        try:

            Produccion.objects.create(
                colmena=colmena,
                registrado_por=request.user,
                producto=request.POST['producto'],
                cantidad=request.POST['cantidad'],
                fecha=request.POST['fecha'],
                observacion=request.POST.get(
                    'observacion',
                    ''
                ),
                estado='Registrada'
            )

            return redirect('lista_produccion')

        except IntegrityError:

            return render(
                request,
                'produccion/form.html',
                {
                    'colmenas': colmenas,
                    'productos': Produccion.PRODUCTOS,
                    'error': (
                        'Ya existe un registro con la misma '
                        'colmena, producto, usuario y fecha.'
                    )
                }
            )

    return render(
        request,
        'produccion/form.html',
        {
            'colmenas': colmenas,
            'productos': Produccion.PRODUCTOS
        }
    )


@login_required
def editar_produccion(request, pk):
    """
    Administrador puede editar cualquier producción.

    El Apicultor únicamente puede editar producción
    perteneciente a sus propias colmenas.

    El Vendedor solamente puede consultar.
    """

    if request.user.rol_efectivo == 'Vendedor':
        return redirect('lista_produccion')

    if request.user.rol_efectivo == 'Apicultor':

        produccion = get_object_or_404(
            Produccion,
            pk=pk,
            colmena__apicultor=request.user
        )

        colmenas = Colmena.objects.filter(
            apicultor=request.user,
            estado='Activa'
        )

    else:

        produccion = get_object_or_404(
            Produccion,
            pk=pk
        )

        colmenas = Colmena.objects.filter(
            estado='Activa'
        )

    if request.method == 'POST':

        # Volvemos a validar que la colmena elegida
        # esté permitida para el usuario.
        colmena = get_object_or_404(
            colmenas,
            pk=request.POST['colmena']
        )

        try:

            produccion.colmena = colmena
            produccion.producto = request.POST['producto']
            produccion.cantidad = request.POST['cantidad']
            produccion.fecha = request.POST['fecha']
            produccion.observacion = request.POST.get(
                'observacion',
                ''
            )

            produccion.save()

            return redirect('lista_produccion')

        except IntegrityError:

            return render(
                request,
                'produccion/form.html',
                {
                    'produccion': produccion,
                    'colmenas': colmenas,
                    'productos': Produccion.PRODUCTOS,
                    'error': (
                        'Ya existe otro registro con la misma '
                        'colmena, producto, usuario y fecha.'
                    )
                }
            )

    return render(
        request,
        'produccion/form.html',
        {
            'produccion': produccion,
            'colmenas': colmenas,
            'productos': Produccion.PRODUCTOS
        }
    )


@login_required
def anular_produccion(request, pk):
    """
    Administrador puede anular cualquier producción.

    El Apicultor únicamente puede anular producción
    correspondiente a sus propias colmenas.

    El Vendedor no puede anular producción.

    El registro no se elimina de la base de datos.
    Su estado cambia a Anulada.
    """

    if request.user.rol_efectivo == 'Vendedor':
        return redirect('lista_produccion')

    if request.user.rol_efectivo == 'Apicultor':

        produccion = get_object_or_404(
            Produccion,
            pk=pk,
            colmena__apicultor=request.user
        )

    else:

        produccion = get_object_or_404(
            Produccion,
            pk=pk
        )

    if request.method == 'POST':

        produccion.estado = 'Anulada'

        produccion.save(
            update_fields=['estado']
        )

        return redirect('lista_produccion')

    return render(
        request,
        'produccion/confirm_delete.html',
        {
            'produccion': produccion
        }
    )