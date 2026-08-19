"""
Comando de gestión para poblar la base de datos con información de
prueba realista: usuarios, colmenas, producción, inventario y ventas.

Uso:
    python manage.py seed_data

Es idempotente: si vuelves a ejecutarlo no duplica registros (usa
get_or_create según el campo único de cada modelo). Para partir de
cero, borra antes db.sqlite3 y corre las migraciones de nuevo.
"""

import random
from datetime import date, timedelta

from django.core.management.base import BaseCommand
from django.db import transaction

from accounts.models import Usuario
from colmenas.models import Colmena
from produccion.models import Produccion
from inventario.models import Insumo
from ventas.models import Venta


class Command(BaseCommand):
    help = "Puebla la base de datos con datos de prueba para Apícola Lapa"

    def add_arguments(self, parser):
        parser.add_argument(
            "--reset-passwords",
            action="store_true",
            help="Fuerza la contraseña 'apicola123' en todos los usuarios creados/existentes de este seed.",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        random.seed(42)  # resultados reproducibles

        usuarios = self._crear_usuarios(options["reset_passwords"])
        colmenas = self._crear_colmenas(usuarios["apicultores"])
        self._crear_produccion(colmenas)
        self._crear_insumos()
        self._crear_ventas(usuarios["vendedores"])

        self.stdout.write(self.style.SUCCESS("\n✅ Datos de prueba cargados correctamente."))
        self.stdout.write(self.style.WARNING(
            "   Usuarios de prueba (contraseña: apicola123):\n"
            "   - admin1 (Administrador)\n"
            "   - apicultor1, apicultor2, apicultor3 (Apicultor)\n"
            "   - vendedor1, vendedor2 (Vendedor)"
        ))

    # ------------------------------------------------------------------
    def _crear_usuarios(self, reset_passwords):
        self.stdout.write("Creando usuarios...")

        definiciones = [
            ("admin1", "Administrador", "Administrador", True),
            ("apicultor1", "Apicultor", "Apicultor", False),
            ("apicultor2", "Apicultor", "Apicultor", False),
            ("apicultor3", "Apicultor", "Apicultor", False),
            ("vendedor1", "Vendedor", "Vendedor", False),
            ("vendedor2", "Vendedor", "Vendedor", False),
        ]

        creados = {"apicultores": [], "vendedores": [], "admin": None}

        for username, rol, first_name, es_superusuario in definiciones:
            usuario, created = Usuario.objects.get_or_create(
                username=username,
                defaults={
                    "email": f"{username}@apicolalapa.pe",
                    "first_name": first_name,
                    "rol": rol,
                    "is_staff": es_superusuario,
                    "is_superuser": es_superusuario,
                },
            )
            if created or reset_passwords:
                usuario.set_password("apicola123")
                usuario.save()
                if created:
                    self.stdout.write(f"  + {username} ({rol})")

            if rol == "Apicultor":
                creados["apicultores"].append(usuario)
            elif rol == "Vendedor":
                creados["vendedores"].append(usuario)
            else:
                creados["admin"] = usuario

        return creados

    # ------------------------------------------------------------------
    def _crear_colmenas(self, apicultores):
        self.stdout.write("Creando colmenas...")

        ubicaciones = [
            "Apiario Pampas, Huancavelica",
            "Apiario Acobamba, Huancavelica",
            "Apiario Izcuchaca, Huancavelica",
            "Apiario Churcampa, Huancavelica",
            "Apiario Colcabamba, Huancavelica",
            "Apiario Tayacaja, Huancavelica",
            "Apiario Lircay, Angaraes",
            "Apiario Yauli, Huancavelica",
        ]
        tipos = ["Langstroth", "Langstroth", "Top Bar", "Dadant"]
        hoy = date.today()

        colmenas = []
        for i, ubicacion in enumerate(ubicaciones, start=1):
            codigo = f"COL-{i:03d}"
            colmena, created = Colmena.objects.get_or_create(
                codigo=codigo,
                defaults={
                    "ubicacion": ubicacion,
                    "fecha_instalacion": hoy - timedelta(days=random.randint(60, 900)),
                    "tipo": random.choice(tipos),
                    "cantidad_colmenas": random.randint(5, 50),
                    "estado": random.choices(
                        ["Activa", "En observación", "Inactiva"],
                        weights=[80, 15, 5],
                    )[0],
                    "apicultor": random.choice(apicultores) if apicultores else None,
                },
            )
            if created:
                self.stdout.write(f"  + {codigo} - {ubicacion}")
            colmenas.append(colmena)

        return colmenas

    # ------------------------------------------------------------------
    def _crear_produccion(self, colmenas):
        self.stdout.write("Creando registros de producción...")

        productos_rangos = {
            "Miel": (5, 40),
            "Polen": (0.5, 6),
            "Propóleo": (0.1, 2),
            "Cera": (0.5, 8),
            "Jalea Real": (0.05, 1.5),
        }
        hoy = date.today()

        if Produccion.objects.exists():
            self.stdout.write("  (ya existen registros, se omite)")
            return

        creados = 0
        for colmena in colmenas:
            if colmena.estado == "Inactiva":
                continue
            # entre 3 y 7 cosechas por colmena en el último año
            for _ in range(random.randint(3, 7)):
                producto = random.choice(list(productos_rangos.keys()))
                minimo, maximo = productos_rangos[producto]
                cantidad = round(random.uniform(minimo, maximo), 2)
                fecha = hoy - timedelta(days=random.randint(1, 365))
                estado = random.choices(["Registrada", "Anulada"], weights=[92, 8])[0]

                Produccion.objects.create(
                    colmena=colmena,
                    producto=producto,
                    cantidad=cantidad,
                    fecha=fecha,
                    observacion=random.choice([
                        "", "", "Cosecha en buenas condiciones.",
                        "Clima favorable durante la temporada.",
                        "Colmena con actividad reducida.",
                    ]),
                    estado=estado,
                )
                creados += 1

        self.stdout.write(f"  + {creados} registros de producción")

    # ------------------------------------------------------------------
    def _crear_insumos(self):
        self.stdout.write("Creando insumos de inventario...")

        insumos = [
            ("Miel a granel", "Materia Prima", 180, "kg", 30),
            ("Cera de opérculo", "Materia Prima", 25, "kg", 5),
            ("Polen fresco", "Materia Prima", 12, "kg", 3),
            ("Frascos de vidrio 500g", "Material Apícola", 400, "unidad", 100),
            ("Frascos de vidrio 250g", "Material Apícola", 250, "unidad", 80),
            ("Etiquetas Apícola Lapa", "Material Apícola", 800, "unidad", 150),
            ("Trajes de apicultor", "Material Apícola", 6, "unidad", 2),
            ("Ahumador", "Material Apícola", 4, "unidad", 1),
            ("Marcos Langstroth", "Material Apícola", 120, "unidad", 20),
            ("Miel envasada 500g", "Producto Terminado", 85, "unidad", 20),
            ("Miel envasada 250g", "Producto Terminado", 60, "unidad", 15),
            ("Jabón de propóleo", "Producto Terminado", 40, "unidad", 10),
            ("Velas de cera de abeja", "Producto Terminado", 30, "unidad", 8),
        ]

        creados = 0
        for nombre, categoria, cantidad, unidad, stock_minimo in insumos:
            _, created = Insumo.objects.get_or_create(
                nombre=nombre,
                defaults={
                    "categoria": categoria,
                    "cantidad": cantidad,
                    "unidad_medida": unidad,
                    "stock_minimo": stock_minimo,
                },
            )
            if created:
                creados += 1

        self.stdout.write(f"  + {creados} insumos")

    # ------------------------------------------------------------------
    def _crear_ventas(self, vendedores):
        self.stdout.write("Creando ventas...")

        if not vendedores:
            self.stdout.write("  (no hay vendedores, se omite)")
            return

        if Venta.objects.exists():
            self.stdout.write("  (ya existen ventas, se omite)")
            return

        clientes = [
            "Mercado Central Pampas", "Bodega San José", "Cooperativa Agraria Tayacaja",
            "Feria Dominical Huancavelica", "Hotel Los Andes", "Restaurante El Colmenar",
            "María Quispe", "Juan Huamán", "Distribuidora Andina S.A.C.",
            "Farmacia Naturista Vida Sana",
        ]
        # (precio_min, precio_max, cantidad_min, cantidad_max) por producto.
        # La cantidad respeta la escala real de cada producto: la miel y la
        # cera se venden por kilos, pero polen, propóleo y jalea real se
        # venden en volúmenes mucho más chicos (son de mayor valor por kg).
        parametros = {
            "Miel": (25, 40, 1, 20),
            "Polen": (35, 55, 0.3, 3),
            "Propóleo": (60, 90, 0.1, 1),
            "Cera": (15, 25, 0.5, 5),
            "Jalea Real": (120, 180, 0.05, 0.5),
        }
        hoy = date.today()

        creadas = 0
        for _ in range(40):
            producto = random.choice(list(parametros.keys()))
            precio_min, precio_max, cant_min, cant_max = parametros[producto]
            venta = Venta.objects.create(
                producto=producto,
                cliente=random.choice(clientes),
                cantidad=round(random.uniform(cant_min, cant_max), 2),
                precio_unitario=round(random.uniform(precio_min, precio_max), 2),
                vendedor=random.choice(vendedores),
                estado=random.choices(["completada", "anulada"], weights=[90, 10])[0],
            )
            # 'fecha' es auto_now_add, así que la ajustamos aparte
            # para distribuir las ventas en el último año.
            fecha_falsa = hoy - timedelta(days=random.randint(1, 365))
            Venta.objects.filter(pk=venta.pk).update(fecha=fecha_falsa)
            creadas += 1

        self.stdout.write(f"  + {creadas} ventas")
