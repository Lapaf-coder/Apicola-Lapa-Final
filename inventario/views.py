from decimal import Decimal, InvalidOperation

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db import transaction

from .models import Insumo, MovimientoInventario


@login_required
def lista_insumos(request):
    """
    Inventario visible para Administrador y Vendedor.
    El Apicultor no gestiona inventario.
    """

    if request.user.rol_efectivo == 'Apicultor':
        return redirect('dashboard')

    insumos = Insumo.objects.all().order_by('nombre')

    return render(
        request,
        'inventario/lista.html',
        {
            'insumos': insumos
        }
    )


@login_required
def crear_insumo(request):
    """
    Registra un nuevo insumo.
    """

    if request.user.rol_efectivo == 'Apicultor':
        return redirect('dashboard')

    if request.method == 'POST':

        try:
            cantidad = Decimal(request.POST['cantidad'])
            stock_minimo = Decimal(request.POST['stock_minimo'])

        except (InvalidOperation, ValueError):
            return render(
                request,
                'inventario/form.html',
                {
                    'error': 'La cantidad o el stock mínimo no son válidos.'
                }
            )

        if cantidad < 0 or stock_minimo < 0:
            return render(
                request,
                'inventario/form.html',
                {
                    'error': 'La cantidad y el stock mínimo no pueden ser negativos.'
                }
            )

        with transaction.atomic():

            insumo = Insumo.objects.create(
                nombre=request.POST['nombre'],
                categoria=request.POST['categoria'],
                cantidad=cantidad,
                unidad_medida=request.POST['unidad_medida'],
                stock_minimo=stock_minimo,
                estado='Activo',
            )

            # Si el insumo empieza con stock,
            # registramos la cantidad inicial como movimiento.
            if cantidad > 0:
                MovimientoInventario.objects.create(
                    insumo=insumo,
                    tipo='Entrada',
                    cantidad=cantidad,
                    motivo='Stock inicial',
                    usuario=request.user
                )

        return redirect('lista_insumos')

    return render(
        request,
        'inventario/form.html'
    )


@login_required
def editar_insumo(request, pk):
    """
    Edita datos generales del insumo.

    La cantidad no debería modificarse directamente.
    Para aumentar o disminuir stock se utilizan movimientos.
    """

    if request.user.rol_efectivo == 'Apicultor':
        return redirect('dashboard')

    insumo = get_object_or_404(
        Insumo,
        pk=pk
    )

    if request.method == 'POST':

        try:
            stock_minimo = Decimal(
                request.POST['stock_minimo']
            )

        except (InvalidOperation, ValueError):

            return render(
                request,
                'inventario/form.html',
                {
                    'insumo': insumo,
                    'error': 'El stock mínimo ingresado no es válido.'
                }
            )

        if stock_minimo < 0:

            return render(
                request,
                'inventario/form.html',
                {
                    'insumo': insumo,
                    'error': 'El stock mínimo no puede ser negativo.'
                }
            )

        insumo.nombre = request.POST['nombre']
        insumo.categoria = request.POST['categoria']
        insumo.unidad_medida = request.POST['unidad_medida']
        insumo.stock_minimo = stock_minimo

        # IMPORTANTE:
        # No modificamos insumo.cantidad aquí.
        # La cantidad cambia mediante Entrada o Salida.

        insumo.save()

        return redirect('lista_insumos')

    return render(
        request,
        'inventario/form.html',
        {
            'insumo': insumo
        }
    )


@login_required
def eliminar_insumo(request, pk):
    """
    Da de baja un insumo.
    No elimina físicamente el registro.
    """

    if request.user.rol_efectivo == 'Apicultor':
        return redirect('dashboard')

    insumo = get_object_or_404(
        Insumo,
        pk=pk
    )

    if request.method == 'POST':

        insumo.estado = 'Inactivo'

        insumo.save(
            update_fields=['estado']
        )

        return redirect('lista_insumos')

    return render(
        request,
        'inventario/confirm_delete.html',
        {
            'insumo': insumo
        }
    )


@login_required
def reactivar_insumo(request, pk):
    """
    Reactiva un insumo previamente dado de baja.
    """

    if request.user.rol_efectivo == 'Apicultor':
        return redirect('dashboard')

    insumo = get_object_or_404(
        Insumo,
        pk=pk
    )

    if request.method == 'POST':

        insumo.estado = 'Activo'

        insumo.save(
            update_fields=['estado']
        )

    return redirect('lista_insumos')


@login_required
def registrar_movimiento(request, pk):
    """
    Registra una Entrada o Salida de inventario.

    Entrada:
        aumenta el stock.

    Salida:
        disminuye el stock.

    No permite retirar una cantidad superior
    al stock disponible.
    """

    if request.user.rol_efectivo == 'Apicultor':
        return redirect('dashboard')

    insumo = get_object_or_404(
        Insumo,
        pk=pk
    )

    # No permitimos movimientos sobre un insumo inactivo.
    if insumo.estado != 'Activo':
        return redirect('lista_insumos')

    if request.method == 'POST':

        tipo = request.POST.get('tipo')
        motivo = request.POST.get('motivo', '').strip()

        try:
            cantidad = Decimal(
                request.POST['cantidad']
            )

        except (InvalidOperation, ValueError):

            return render(
                request,
                'inventario/movimiento_form.html',
                {
                    'insumo': insumo,
                    'error': 'La cantidad ingresada no es válida.'
                }
            )

        if tipo not in ['Entrada', 'Salida']:

            return render(
                request,
                'inventario/movimiento_form.html',
                {
                    'insumo': insumo,
                    'error': 'Debe seleccionar Entrada o Salida.'
                }
            )

        if cantidad <= 0:

            return render(
                request,
                'inventario/movimiento_form.html',
                {
                    'insumo': insumo,
                    'error': 'La cantidad debe ser mayor que cero.'
                }
            )

        if not motivo:

            return render(
                request,
                'inventario/movimiento_form.html',
                {
                    'insumo': insumo,
                    'error': 'Debe indicar el motivo del movimiento.'
                }
            )

        with transaction.atomic():

            # Bloqueamos el registro mientras actualizamos el stock.
            insumo_actual = Insumo.objects.select_for_update().get(
                pk=insumo.pk
            )

            if tipo == 'Salida':

                if cantidad > insumo_actual.cantidad:

                    return render(
                        request,
                        'inventario/movimiento_form.html',
                        {
                            'insumo': insumo_actual,
                            'error': (
                                f'Stock insuficiente. '
                                f'Solo hay {insumo_actual.cantidad} '
                                f'{insumo_actual.unidad_medida} disponibles.'
                            )
                        }
                    )

                insumo_actual.cantidad -= cantidad

            else:

                insumo_actual.cantidad += cantidad

            insumo_actual.save(
                update_fields=['cantidad']
            )

            MovimientoInventario.objects.create(
                insumo=insumo_actual,
                tipo=tipo,
                cantidad=cantidad,
                motivo=motivo,
                usuario=request.user
            )

        return redirect('lista_insumos')

    return render(
        request,
        'inventario/movimiento_form.html',
        {
            'insumo': insumo
        }
    )


@login_required
def historial_movimientos(request):
    """
    Muestra el historial completo de entradas
    y salidas del inventario.
    """

    if request.user.rol_efectivo == 'Apicultor':
        return redirect('dashboard')

    movimientos = MovimientoInventario.objects.select_related(
        'insumo',
        'usuario'
    ).order_by('-fecha')

    return render(
        request,
        'inventario/movimientos.html',
        {
            'movimientos': movimientos
        }
    )