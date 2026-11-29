"""
Pruebas del CRUD de ordenes de trabajo.

Se ejecutan con: python manage.py test
Cubren las cuatro operaciones del CRUD y la restriccion de acceso.
"""
import datetime
import io
import shutil
import tempfile

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db.models import ProtectedError
from django.test import TestCase, override_settings
from django.urls import reverse
from PIL import Image

from .models import Cliente, OrdenTrabajo, Vehiculo


def imagen_de_prueba(nombre='falla.png'):
    """Genera un PNG mínimo en memoria para probar la subida de la foto."""
    buffer = io.BytesIO()
    Image.new('RGB', (12, 12), (200, 0, 0)).save(buffer, format='PNG')
    return SimpleUploadedFile(nombre, buffer.getvalue(), content_type='image/png')


MEDIA_DE_PRUEBA = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=MEDIA_DE_PRUEBA)
class OrdenTrabajoCrudTest(TestCase):

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(MEDIA_DE_PRUEBA, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        self.usuario = User.objects.create_user('jefe', password='taller2026')
        self.cliente_taller = Cliente.objects.create(
            name='Transportes Quilicura SpA',
            rut='76543210-3',
            telefono='+56 9 8765 4321',
            correo='flota@tquilicura.cl',
        )
        self.vehiculo = Vehiculo.objects.create(
            patente='JKLM12',
            marca='Mercedes-Benz',
            modelo='Actros 2645',
            anio=2019,
            cliente=self.cliente_taller,
        )
        self.orden = OrdenTrabajo.objects.create(
            folio='OT-2026-001',
            vehiculo=self.vehiculo,
            motivo='Cambio de pastillas de freno',
            kilometraje=412500,
            estado=OrdenTrabajo.RECIBIDO,
            mecanico='Luis Caceres',
            fecha_ingreso=datetime.date.today(),
        )

    def test_listado_exige_sesion(self):
        """Sin sesion iniciada el listado redirige al login."""
        respuesta = self.client.get(reverse('taller:inicio'))
        self.assertEqual(respuesta.status_code, 302)

    def test_listado_muestra_la_orden(self):
        self.client.login(username='jefe', password='taller2026')
        respuesta = self.client.get(reverse('taller:inicio'))
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, 'OT-2026-001')

    def test_crear_orden(self):
        self.client.login(username='jefe', password='taller2026')
        respuesta = self.client.post(reverse('taller:orden-crear'), {
            'folio': 'OT-2026-002',
            'vehiculo': self.vehiculo.pk,
            'motivo': 'Revision de sistema de enfriamiento',
            'kilometraje': 287300,
            'estado': OrdenTrabajo.DIAGNOSTICO,
            'mecanico': 'Marco Araya',
            'fecha_ingreso': datetime.date.today().isoformat(),
        })
        self.assertEqual(respuesta.status_code, 302)
        self.assertTrue(OrdenTrabajo.objects.filter(folio='OT-2026-002').exists())

    def test_editar_orden(self):
        self.client.login(username='jefe', password='taller2026')
        respuesta = self.client.post(
            reverse('taller:orden-editar', kwargs={'pk': self.orden.pk}),
            {
                'folio': self.orden.folio,
                'vehiculo': self.vehiculo.pk,
                'motivo': self.orden.motivo,
                'kilometraje': self.orden.kilometraje,
                'estado': OrdenTrabajo.LISTO,
                'mecanico': self.orden.mecanico,
                'fecha_ingreso': self.orden.fecha_ingreso.isoformat(),
            },
        )
        self.assertEqual(respuesta.status_code, 302)
        self.orden.refresh_from_db()
        self.assertEqual(self.orden.estado, OrdenTrabajo.LISTO)

    def test_eliminar_pide_confirmacion(self):
        """Un GET no debe borrar nada, solo mostrar la confirmacion."""
        self.client.login(username='jefe', password='taller2026')
        respuesta = self.client.get(
            reverse('taller:orden-eliminar', kwargs={'pk': self.orden.pk})
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(OrdenTrabajo.objects.count(), 1)

    def test_eliminar_con_post(self):
        self.client.login(username='jefe', password='taller2026')
        respuesta = self.client.post(
            reverse('taller:orden-eliminar', kwargs={'pk': self.orden.pk})
        )
        self.assertEqual(respuesta.status_code, 302)
        self.assertEqual(OrdenTrabajo.objects.count(), 0)

    def test_kilometraje_imposible_es_rechazado(self):
        self.client.login(username='jefe', password='taller2026')
        respuesta = self.client.post(reverse('taller:orden-crear'), {
            'folio': 'OT-2026-999',
            'vehiculo': self.vehiculo.pk,
            'motivo': 'Prueba de validacion',
            'kilometraje': 99000000,
            'estado': OrdenTrabajo.RECIBIDO,
            'mecanico': 'Marco Araya',
            'fecha_ingreso': datetime.date.today().isoformat(),
        })
        self.assertEqual(respuesta.status_code, 200)
        self.assertFalse(OrdenTrabajo.objects.filter(folio='OT-2026-999').exists())

    def test_editar_no_pierde_la_foto(self):
        """
        Comprueba la correccion de la vista de edicion: en el ejemplo
        entregado no se pasaba request.FILES y la imagen se perdia.
        """
        self.client.login(username='jefe', password='taller2026')
        self.orden.foto = imagen_de_prueba()
        self.orden.save()
        nombre_original = self.orden.foto.name
        self.client.post(
            reverse('taller:orden-editar', kwargs={'pk': self.orden.pk}),
            {
                'folio': self.orden.folio,
                'vehiculo': self.vehiculo.pk,
                'motivo': 'Motivo actualizado',
                'kilometraje': self.orden.kilometraje,
                'estado': OrdenTrabajo.LISTO,
                'mecanico': self.orden.mecanico,
                'fecha_ingreso': self.orden.fecha_ingreso.isoformat(),
            },
        )
        self.orden.refresh_from_db()
        self.assertEqual(self.orden.motivo, 'Motivo actualizado')
        self.assertEqual(self.orden.foto.name, nombre_original)

    def test_no_se_puede_borrar_un_cliente_con_vehiculos(self):
        """Comprueba que on_delete=PROTECT protege el historial."""
        with self.assertRaises(ProtectedError):
            self.cliente_taller.delete()

    def test_el_listado_se_pagina_de_diez_en_diez(self):
        self.client.login(username='jefe', password='taller2026')
        for numero in range(2, 15):
            OrdenTrabajo.objects.create(
                folio='OT-2026-%03d' % numero,
                vehiculo=self.vehiculo,
                motivo='Orden de relleno',
                kilometraje=400000 + numero,
                estado=OrdenTrabajo.RECIBIDO,
                mecanico='Marco Araya',
                fecha_ingreso=datetime.date.today(),
            )
        respuesta = self.client.get(reverse('taller:inicio'))
        self.assertEqual(len(respuesta.context['ordenes']), 10)
        self.assertEqual(respuesta.context['pagina'].paginator.num_pages, 2)

    def test_el_cierre_de_sesion_exige_post(self):
        """Un GET no debe cerrar la sesion."""
        self.client.login(username='jefe', password='taller2026')
        self.assertEqual(self.client.get(reverse('taller:log-out')).status_code, 405)
        self.assertEqual(self.client.post(reverse('taller:log-out')).status_code, 302)
