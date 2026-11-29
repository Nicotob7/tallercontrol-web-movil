"""
Comando para cargar datos de prueba.

Se ejecuta con: python manage.py cargar_datos
Crea un usuario administrador, tres clientes, cinco vehiculos y seis
órdenes de trabajo, para poder revisar el CRUD sin tener que ingresar
todo a mano.
"""
import datetime

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from apps.taller.models import Cliente, OrdenTrabajo, Vehiculo


class Command(BaseCommand):
    help = 'Carga datos de prueba en la base de datos local.'

    def handle(self, *args, **options):
        if not User.objects.filter(username='jefetaller').exists():
            User.objects.create_superuser(
                'jefetaller', 'jefe@dieselnorte.cl', 'taller2026'
            )
            self.stdout.write('Usuario jefetaller creado (clave: taller2026).')

        datos_clientes = [
            ('Transportes Quilicura SpA', '76543210-3', '+56 9 8765 4321',
             'flota@tquilicura.cl'),
            ('Áridos del Maipo Ltda', '77112233-7', '+56 9 7654 3210',
             'operaciones@aridosmaipo.cl'),
            ('Juan Pérez Soto', '12345678-5', '+56 9 6543 2109',
             'jperez@correo.cl'),
        ]
        clientes = []
        for nombre, rut, telefono, correo in datos_clientes:
            cliente, _ = Cliente.objects.update_or_create(
                rut=rut,
                defaults={'name': nombre, 'telefono': telefono, 'correo': correo},
            )
            clientes.append(cliente)

        datos_vehiculos = [
            ('JKLM12', 'Mercedes-Benz', 'Actros 2645', 2019, 0),
            ('BCDF45', 'Volvo', 'FH 460', 2021, 0),
            ('GHJK78', 'Scania', 'R 450', 2018, 1),
            ('LMNP11', 'Freightliner', 'Cascadia', 2022, 1),
            ('QRST33', 'Hino', '500 Series', 2017, 2),
        ]
        vehiculos = []
        for patente, marca, modelo, anio, indice in datos_vehiculos:
            vehiculo, _ = Vehiculo.objects.update_or_create(
                patente=patente,
                defaults={
                    'marca': marca,
                    'modelo': modelo,
                    'anio': anio,
                    'cliente': clientes[indice],
                },
            )
            vehiculos.append(vehiculo)

        hoy = datetime.date.today()
        datos_ordenes = [
            ('OT-2026-001', 0, 'Cambio de pastillas de freno delanteras',
             412500, OrdenTrabajo.REPARACION, 'Luis Cáceres', 1),
            ('OT-2026-002', 1, 'Revisión de sistema de enfriamiento',
             287300, OrdenTrabajo.DIAGNOSTICO, 'Marco Araya', 2),
            ('OT-2026-003', 2, 'Falla intermitente en luces de tablero',
             655900, OrdenTrabajo.ESPERA_REPUESTO, 'Luis Cáceres', 4),
            ('OT-2026-004', 3, 'Mantención programada de 20.000 km',
             98100, OrdenTrabajo.LISTO, 'Héctor Muñoz', 6),
            ('OT-2026-005', 4, 'Ruido en suspensión trasera',
             734200, OrdenTrabajo.RECIBIDO, 'Marco Araya', 0),
            ('OT-2026-006', 0, 'Cambio de filtro de petróleo y aceite',
             415800, OrdenTrabajo.ENTREGADO, 'Héctor Muñoz', 9),
        ]
        for folio, indice, motivo, km, estado, mecanico, dias in datos_ordenes:
            OrdenTrabajo.objects.update_or_create(
                folio=folio,
                defaults={
                    'vehiculo': vehiculos[indice],
                    'motivo': motivo,
                    'kilometraje': km,
                    'estado': estado,
                    'mecanico': mecanico,
                    'fecha_ingreso': hoy - datetime.timedelta(days=dias),
                },
            )

        self.stdout.write(self.style.SUCCESS(
            'Datos de prueba cargados: %d clientes, %d vehículos, %d órdenes.' % (
                Cliente.objects.count(),
                Vehiculo.objects.count(),
                OrdenTrabajo.objects.count(),
            )
        ))
