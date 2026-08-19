from decimal import Decimal, ROUND_HALF_UP

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.db.models import Sum

from produccion.models import Produccion
from colmenas.models import Colmena
from .models import Usuario


def login_usuario(request):

    if request.method == "POST":

        username = request.POST['username']
        password = request.POST['password']

        usuario = authenticate(
            request,
            username=username,
            password=password
        )

        if usuario is not None:
            login(request, usuario)
            return redirect('dashboard')

    return render(request, 'registration/login.html')


@login_required
def cerrar_sesion(request):

    logout(request)

    return redirect('login')


@login_required
def dashboard(request):

    from inventario.models import Insumo
    from ventas.models import Venta

    total_colmenas = Colmena.objects.filter(
        estado='Activa'
    ).count()

    hoy = timezone.localdate()

    produccion_mes = Produccion.objects.filter(
        estado='Registrada',
        fecha__year=hoy.year,
        fecha__month=hoy.month,
    ).aggregate(
        total=Sum('cantidad')
    )['total'] or 0

    total_inventario = Insumo.objects.count()

    ventas_soles = sum(
        v.total
        for v in Venta.objects.filter(
            estado='completada'
        )
    )

    ventas_soles = Decimal(
        ventas_soles
    ).quantize(
        Decimal('0.01'),
        rounding=ROUND_HALF_UP
    )

    datos = {
        "colmenas": total_colmenas,
        "produccion": produccion_mes,
        "inventario": total_inventario,
        "ventas": ventas_soles,
    }

    return render(
        request,
        'dashboard.html',
        datos
    )


@login_required
def usuario_list(request):

    if request.user.rol_efectivo != 'Administrador':
        return redirect('dashboard')

    usuarios = Usuario.objects.all()

    return render(
        request,
        'accounts/usuario_list.html',
        {
            'usuarios': usuarios
        }
    )


@login_required
def usuario_create(request):

    if request.user.rol_efectivo != 'Administrador':
        return redirect('dashboard')

    if request.method == 'POST':

        username = request.POST['username']
        password = request.POST['password']
        email = request.POST.get('email', '')
        rol = request.POST['rol']

        Usuario.objects.create_user(
            username=username,
            password=password,
            email=email,
            rol=rol,
        )

        return redirect('usuario_list')

    return render(
        request,
        'accounts/usuario_form.html',
        {
            'editar': False
        }
    )


@login_required
def usuario_edit(request, id):

    if request.user.rol_efectivo != 'Administrador':
        return redirect('dashboard')

    usuario = get_object_or_404(
        Usuario,
        id=id
    )

    if request.method == 'POST':

        usuario.username = request.POST['username']
        usuario.email = request.POST.get(
            'email',
            ''
        )
        usuario.rol = request.POST['rol']

        password = request.POST.get(
            'password',
            ''
        )

        if password:
            usuario.set_password(password)

        usuario.save()

        return redirect('usuario_list')

    return render(
        request,
        'accounts/usuario_form.html',
        {
            'usuario': usuario,
            'editar': True
        }
    )


@login_required
def usuario_estado(request, id):

    if request.user.rol_efectivo != 'Administrador':
        return redirect('dashboard')

    usuario = get_object_or_404(
        Usuario,
        id=id
    )

    # Evita que el administrador se desactive
    # accidentalmente a sí mismo.
    if usuario == request.user:
        return redirect('usuario_list')

    usuario.is_active = not usuario.is_active
    usuario.save()

    return redirect('usuario_list')