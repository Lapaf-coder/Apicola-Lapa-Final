from django.db import models
from django.conf import settings
from produccion.models import Produccion


class Venta(models.Model):

    PRODUCTOS = (
        ('Miel', 'Miel'),
        ('Polen', 'Polen'),
        ('Propóleo', 'Propóleo'),
        ('Cera', 'Cera'),
        ('Jalea Real', 'Jalea Real'),
    )

    ESTADOS = (
        ('completada', 'Completada'),
        ('anulada', 'Anulada'),
    )

    # Relación con el módulo de Producción
    produccion = models.ForeignKey(
        Produccion,
        on_delete=models.PROTECT,
        related_name='ventas',
        null=True,
        blank=True
    )

    producto = models.CharField(
        max_length=30,
        choices=PRODUCTOS
    )

    cliente = models.CharField(
        max_length=100
    )

    cantidad = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    precio_unitario = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    fecha = models.DateField(
        auto_now_add=True
    )

    vendedor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='ventas',
        limit_choices_to={'rol': 'Vendedor'},
    )

    estado = models.CharField(
        max_length=10,
        choices=ESTADOS,
        default='completada'
    )

    @property
    def total(self):
        return self.cantidad * self.precio_unitario

    def __str__(self):
        return f"{self.producto} - {self.cliente}"