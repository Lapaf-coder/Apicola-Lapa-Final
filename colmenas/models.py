from django.db import models
from django.conf import settings


class Colmena(models.Model):
    ESTADO = (
        ('Activa', 'Activa'),
        ('En observación', 'En observación'),
        ('Inactiva', 'Inactiva'),
    )

    codigo = models.CharField(max_length=20, unique=True)
    ubicacion = models.CharField(max_length=150)
    fecha_instalacion = models.DateField()
    tipo = models.CharField(max_length=50)
    cantidad_colmenas = models.IntegerField()
    estado = models.CharField(
        max_length=20,
        choices=ESTADO,
        default='Activa'
    )
    apicultor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='colmenas',
        limit_choices_to={'rol': 'Apicultor'},
        verbose_name='Apicultor responsable',
    )

    def __str__(self):
        return self.codigo
