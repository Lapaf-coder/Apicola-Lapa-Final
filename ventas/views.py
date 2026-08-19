from decimal import Decimal, InvalidOperation

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db import transaction

from .models import Venta
from produccion.models import Produccion
from accounts.models import Usuario


@login_required
def lista_ventas(request):
    """
    Administrador ve todas las ventas.
    El Vendedor solo ve las suyas.
    El Apicultor no accede.
    """

    if request.user.rol_efectivo == 'Apicultor':
        return redirect('dashboard')

    if request.user.rol_efectivo == 'Vendedor':
        ventas = Venta.objects.filter(
            vendedor=request.user
        )
    else:
        ventas = Venta.objects.all()

    return render(
        request,
        'ventas/lista.html',
        {
            'ventas': ventas
        }
    )


@login_required
def crear_venta(request):

    if request.user.rol_efectivo == 'Apicultor':
        return redirect('dashboard')

    vendedores = Usuario.objects.filter(
        rol='Vendedor'
    )

    producciones = Produccion.objects.filter(
        estado='Registrada',
        cantidad__gt=0
    )

    if request.method == 'POST':

        try:
            cantidad_venta = Decimal(
                request.POST['cantidad']
            )

            precio_unitario = Decimal(
                request.POST['precio_unitario']
            )

        except (InvalidOperation, ValueError):
            return render(
                request,
                'ventas/form.html',
                {
                    'vendedores': vendedores,
                    'producciones': producciones,
                    'error': 'La cantidad o el precio ingresado no es válido.'
                }
            )

        if cantidad_venta <= 0:
            return render(
                request,
                'ventas/form.html',
                {
                    'vendedores': vendedores,
                    'producciones': producciones,
                    'error': 'La cantidad debe ser mayor que 0.'
                }
            )

        if precio_unitario <= 0:
            return render(
                request,
                'ventas/form.html',
                {
                    'vendedores': vendedores,
                    'producciones': producciones,
                    'error': 'El precio unitario debe ser mayor que 0.'
                }
            )

        try:
            with transaction.atomic():

                produccion = Produccion.objects.select_for_update().get(
                    pk=request.POST['produccion'],
                    estado='Registrada'
                )

                if cantidad_venta > produccion.cantidad:
                    return render(
                        request,
                        'ventas/form.html',
                        {
                            'vendedores': vendedores,
                            'producciones': producciones,
                            'error': (
                                f'Stock insuficiente. '
                                f'Solo hay {produccion.cantidad} Kg '
                                f'disponibles de {produccion.producto}.'
                            )
                        }
                    )

                if request.user.rol_efectivo == 'Administrador':
                    vendedor_id = request.POST['vendedor']
                else:
                    vendedor_id = request.user.id

                Venta.objects.create(
                    produccion=produccion,

                    # El producto sale automáticamente
                    # de la producción seleccionada.
                    producto=produccion.producto,

                    cliente=request.POST['cliente'],
                    cantidad=cantidad_venta,
                    precio_unitario=precio_unitario,
                    vendedor_id=vendedor_id,
                    estado='completada'
                )

                # Descontar de la producción
                produccion.cantidad -= cantidad_venta
                produccion.save(
                    update_fields=['cantidad']
                )

            return redirect('lista_ventas')

        except Produccion.DoesNotExist:
            return render(
                request,
                'ventas/form.html',
                {
                    'vendedores': vendedores,
                    'producciones': producciones,
                    'error': (
                        'La producción seleccionada no existe '
                        'o ya no está disponible.'
                    )
                }
            )

    return render(
        request,
        'ventas/form.html',
        {
            'vendedores': vendedores,
            'producciones': producciones
        }
    )


@login_required
def anular_venta(request, pk):
    """
    Anula la venta y devuelve la cantidad
    a la producción de origen.
    """

    if request.user.rol_efectivo == 'Apicultor':
        return redirect('dashboard')

    venta = get_object_or_404(
        Venta,
        pk=pk
    )

    if (
        request.user.rol_efectivo == 'Vendedor'
        and venta.vendedor != request.user
    ):
        return redirect('lista_ventas')

    if request.method == 'POST':

        # Solo devolver stock si la venta
        # todavía estaba completada.
        if venta.estado == 'completada':

            with transaction.atomic():

                if venta.produccion:

                    produccion = Produccion.objects.select_for_update().get(
                        pk=venta.produccion.pk
                    )

                    produccion.cantidad += venta.cantidad

                    produccion.save(
                        update_fields=['cantidad']
                    )

                venta.estado = 'anulada'

                venta.save(
                    update_fields=['estado']
                )

        return redirect('lista_ventas')

    return render(
        request,
        'ventas/confirm_delete.html',
        {
            'venta': venta
        }
    )