from django.db import models
from django.conf import settings


class Insumo(models.Model):

    CATEGORIAS = (
        ('Materia Prima', 'Materia Prima'),
        ('Producto Terminado', 'Producto Terminado'),
        ('Material Apícola', 'Material Apícola'),
    )

    ESTADOS = (
        ('Activo', 'Activo'),
        ('Inactivo', 'Inactivo'),
    )

    nombre = models.CharField(max_length=100)

    categoria = models.CharField(
        max_length=30,
        choices=CATEGORIAS
    )

    cantidad = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    unidad_medida = models.CharField(
        max_length=20
    )

    stock_minimo = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    fecha_actualizacion = models.DateField(
        auto_now=True
    )

    estado = models.CharField(
        max_length=10,
        choices=ESTADOS,
        default='Activo'
    )

    def __str__(self):
        return self.nombre

    @property
    def bajo_stock(self):
        return self.cantidad <= self.stock_minimo


class MovimientoInventario(models.Model):

    TIPOS = (
        ('Entrada', 'Entrada'),
        ('Salida', 'Salida'),
    )

    insumo = models.ForeignKey(
        Insumo,
        on_delete=models.PROTECT,
        related_name='movimientos'
    )

    tipo = models.CharField(
        max_length=10,
        choices=TIPOS
    )

    cantidad = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    motivo = models.CharField(
        max_length=200
    )

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='movimientos_inventario'
    )

    fecha = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.tipo} - {self.insumo.nombre} - {self.cantidad}"