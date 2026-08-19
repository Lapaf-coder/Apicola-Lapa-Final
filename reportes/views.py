from io import BytesIO

from django.shortcuts import render
from django.http import HttpResponse
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from produccion.models import Produccion
from ventas.models import Venta
from colmenas.models import Colmena


def _filtrar_por_fecha(queryset, request, campo='fecha'):
    inicio = request.GET.get('fecha_inicio')
    fin = request.GET.get('fecha_fin')
    if inicio:
        queryset = queryset.filter(**{f'{campo}__gte': inicio})
    if fin:
        queryset = queryset.filter(**{f'{campo}__lte': fin})
    return queryset


# Colores de marca de Apícola Lapa, reutilizados en cada export.
_COLOR_ENCABEZADO = "FFC107"  # amarillo miel
_FUENTE = "Calibri"


def _hoja_excel(titulo, encabezados, filas, columnas_moneda=None, columnas_decimal=None):
    """Arma un Workbook de una sola hoja con estilo: encabezado en negrita
    con fondo ámbar, bordes, columnas autoajustadas y formato de moneda/
    número donde corresponde.

    columnas_moneda / columnas_decimal: índices (base 0) de columnas a las
    que aplicar formato "S/ #,##0.00" o "#,##0.00" respectivamente.
    """
    columnas_moneda = columnas_moneda or []
    columnas_decimal = columnas_decimal or []

    wb = Workbook()
    ws = wb.active
    ws.title = titulo

    borde_fino = Side(style="thin", color="D9D9D9")
    borde_celda = Border(left=borde_fino, right=borde_fino, top=borde_fino, bottom=borde_fino)

    # Encabezado
    for col_idx, texto in enumerate(encabezados, start=1):
        celda = ws.cell(row=1, column=col_idx, value=texto)
        celda.font = Font(name=_FUENTE, bold=True, color="1F1300")
        celda.fill = PatternFill(start_color=_COLOR_ENCABEZADO, end_color=_COLOR_ENCABEZADO, fill_type="solid")
        celda.alignment = Alignment(horizontal="center", vertical="center")
        celda.border = borde_celda
    ws.row_dimensions[1].height = 20
    ws.freeze_panes = "A2"

    # Filas de datos
    for fila_idx, fila in enumerate(filas, start=2):
        for col_idx, valor in enumerate(fila, start=1):
            celda = ws.cell(row=fila_idx, column=col_idx, value=valor)
            celda.font = Font(name=_FUENTE)
            celda.border = borde_celda
            if (col_idx - 1) in columnas_moneda:
                celda.number_format = 'S/ #,##0.00'
            elif (col_idx - 1) in columnas_decimal:
                celda.number_format = '#,##0.00'
            if fila_idx % 2 == 0:
                celda.fill = PatternFill(start_color="FFF8E1", end_color="FFF8E1", fill_type="solid")

    # Autoajuste de ancho de columna según el contenido más largo
    for col_idx, encabezado in enumerate(encabezados, start=1):
        letra = get_column_letter(col_idx)
        ancho_max = len(str(encabezado))
        for fila in filas:
            valor = fila[col_idx - 1]
            ancho_max = max(ancho_max, len(str(valor)) if valor is not None else 0)
        ws.column_dimensions[letra].width = min(ancho_max + 4, 40)

    return wb


def _respuesta_excel(wb, nombre_archivo):
    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    response = HttpResponse(
        buffer.getvalue(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    )
    response['Content-Disposition'] = f'attachment; filename="{nombre_archivo}"'
    return response


@login_required
def reporte_general(request):
    rol = request.user.rol_efectivo

    contexto = {
        'fecha_inicio': request.GET.get('fecha_inicio', ''),
        'fecha_fin': request.GET.get('fecha_fin', ''),
    }

    if rol in ('Administrador', 'Apicultor'):
        producciones = Produccion.objects.filter(estado='Registrada')
        producciones = _filtrar_por_fecha(producciones, request)
        if rol == 'Apicultor':
            producciones = producciones.filter(colmena__apicultor=request.user)

        contexto['produccion_total'] = producciones.aggregate(t=Sum('cantidad'))['t'] or 0
        contexto['produccion_por_producto'] = (
            producciones.values('producto').annotate(total=Sum('cantidad')).order_by('-total')
        )
        contexto['colmenas_activas'] = Colmena.objects.filter(estado='Activa').count()

    if rol in ('Administrador', 'Vendedor'):
        ventas = Venta.objects.filter(estado='completada')
        ventas = _filtrar_por_fecha(ventas, request)
        if rol == 'Vendedor':
            ventas = ventas.filter(vendedor=request.user)

        contexto['ventas_total_soles'] = sum(v.total for v in ventas)
        contexto['ventas_por_producto'] = (
            ventas.values('producto').annotate(
                cantidad=Sum('cantidad')
            ).order_by('-cantidad')
        )

    return render(request, 'reportes/general.html', contexto)


@login_required
def exportar_produccion_csv(request):
    """El nombre de la función se mantiene por compatibilidad con las URLs
    existentes, pero ahora genera un archivo .xlsx con estilo."""
    if request.user.rol_efectivo == 'Vendedor':
        producciones = Produccion.objects.none()
    elif request.user.rol_efectivo == 'Apicultor':
        producciones = Produccion.objects.filter(
            estado='Registrada', colmena__apicultor=request.user
        )
    else:
        producciones = Produccion.objects.filter(estado='Registrada')

    producciones = _filtrar_por_fecha(producciones, request)

    encabezados = ['Colmena', 'Producto', 'Cantidad (Kg)', 'Fecha', 'Observación']
    filas = [
        [p.colmena.codigo, p.producto, float(p.cantidad), p.fecha.strftime('%d/%m/%Y'), p.observacion or '']
        for p in producciones
    ]

    wb = _hoja_excel('Producción', encabezados, filas, columnas_decimal=[2])
    return _respuesta_excel(wb, 'reporte_produccion.xlsx')


@login_required
def exportar_ventas_csv(request):
    """El nombre de la función se mantiene por compatibilidad con las URLs
    existentes, pero ahora genera un archivo .xlsx con estilo."""
    if request.user.rol_efectivo == 'Apicultor':
        ventas = Venta.objects.none()
    elif request.user.rol_efectivo == 'Vendedor':
        ventas = Venta.objects.filter(estado='completada', vendedor=request.user)
    else:
        ventas = Venta.objects.filter(estado='completada')

    ventas = _filtrar_por_fecha(ventas, request)

    encabezados = ['Producto', 'Cliente', 'Cantidad', 'Precio Unitario', 'Total', 'Fecha', 'Vendedor']
    filas = [
        [
            v.producto, v.cliente, float(v.cantidad), float(v.precio_unitario),
            float(v.total), v.fecha.strftime('%d/%m/%Y'), v.vendedor.username,
        ]
        for v in ventas
    ]

    wb = _hoja_excel('Ventas', encabezados, filas, columnas_moneda=[3, 4], columnas_decimal=[2])
    return _respuesta_excel(wb, 'reporte_ventas.xlsx')