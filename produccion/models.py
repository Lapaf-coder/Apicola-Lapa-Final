from django.db import models
from django.conf import settings
from colmenas.models import Colmena


class Produccion(models.Model):

    PRODUCTOS = (
        ('Miel', 'Miel'),
        ('Polen', 'Polen'),
        ('Propóleo', 'Propóleo'),
        ('Cera', 'Cera'),
        ('Jalea Real', 'Jalea Real'),
    )

    ESTADOS = (
        ('Registrada', 'Registrada'),
        ('Anulada', 'Anulada'),
    )

    # Primera ForeignKey
    colmena = models.ForeignKey(
        Colmena,
        on_delete=models.CASCADE,
        related_name='producciones'
    )

    # Segunda ForeignKey
    registrado_por = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='producciones_registradas',
        null=True,
        blank=True
    )

    producto = models.CharField(
        max_length=30,
        choices=PRODUCTOS
    )

    cantidad = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    fecha = models.DateField()

    observacion = models.TextField(
        blank=True,
        null=True
    )

    estado = models.CharField(
        max_length=15,
        choices=ESTADOS,
        default='Registrada'
    )

    class Meta:
        unique_together = (
            'colmena',
            'registrado_por',
            'producto',
            'fecha',
        )

    def __str__(self):
        return f"{self.producto} - {self.colmena.codigo}"