"""
Modelos de TallerControl.

Se mantiene la idea del ejemplo entregado en clases: clases abstractas con
los campos comunes, un modelo de catálogo y un modelo principal que apunta
al catálogo con una llave foránea. Lo que cambia es el dominio: en vez de
películas y categorías se modelan clientes, vehículos y órdenes de trabajo.
"""
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, RegexValidator
from django.db import models
from django.urls import reverse_lazy


def validar_rut(valor):
    """Valida el dígito verificador del RUT con el módulo 11."""
    try:
        cuerpo, digito = valor.split('-')
        numero = int(cuerpo)
    except (ValueError, AttributeError):
        raise ValidationError('El RUT debe tener el formato 12345678-9.')
    suma = 0
    multiplicador = 2
    for caracter in reversed(cuerpo):
        suma += int(caracter) * multiplicador
        multiplicador = 2 if multiplicador == 7 else multiplicador + 1
    resto = 11 - (suma % 11)
    esperado = {11: '0', 10: 'K'}.get(resto, str(resto))
    if digito.upper() != esperado:
        raise ValidationError('El dígito verificador del RUT no corresponde.')


class Marcas(models.Model):
    """
    Clase abstracta con las marcas de tiempo. Sale de la clase BaseName del
    ejemplo entregado en clases, separando las fechas del campo de nombre,
    porque no todos los modelos del taller se identifican por un nombre.
    """

    created = models.DateTimeField(auto_now_add=True, verbose_name='Creado')
    updated = models.DateTimeField(auto_now=True, verbose_name='Actualizado')

    class Meta:
        abstract = True


class BaseName(Marcas):
    """Clase abstracta del ejemplo entregado en clases: nombre más fechas."""

    name = models.CharField(max_length=150, verbose_name='Nombre')

    class Meta:
        abstract = True

    def __str__(self):
        return self.name


class Cliente(BaseName):
    """Empresa de transporte o dueño de camión que lleva vehículos al taller."""

    rut = models.CharField(
        max_length=12,
        unique=True,
        verbose_name='RUT',
        validators=[
            RegexValidator(
                regex=r'^\d{7,8}-[0-9kK]$',
                message='El RUT debe tener el formato 12345678-9.',
            ),
            validar_rut,
        ],
    )
    telefono = models.CharField(max_length=20, verbose_name='Teléfono')
    correo = models.EmailField(verbose_name='Correo')

    class Meta:
        verbose_name = 'Cliente'
        verbose_name_plural = 'Clientes'
        ordering = ['name']


class Vehiculo(Marcas):
    """Camión de un cliente. Se identifica por su patente."""

    patente = models.CharField(
        max_length=6,
        unique=True,
        verbose_name='Patente',
        validators=[RegexValidator(
            # Formato chileno: cuatro letras y dos números (BCDF12) para las
            # placas nuevas, o dos letras y cuatro números (AB1234) para las
            # antiguas que todavía circulan.
            regex=r'^([A-Z]{4}[0-9]{2}|[A-Z]{2}[0-9]{4})$',
            message='La patente debe tener el formato BCDF12 o AB1234.',
        )],
    )
    marca = models.CharField(max_length=60, verbose_name='Marca')
    modelo = models.CharField(max_length=60, verbose_name='Modelo')
    anio = models.PositiveIntegerField(
        verbose_name='Año',
        validators=[MinValueValidator(1950)],
    )
    cliente = models.ForeignKey(
        Cliente,
        on_delete=models.PROTECT,
        related_name='vehiculos',
        verbose_name='Cliente',
    )

    class Meta:
        verbose_name = 'Vehículo'
        verbose_name_plural = 'Vehículos'
        ordering = ['patente']

    def clean(self):
        """Normaliza la patente para que siempre quede en mayúsculas."""
        if self.patente:
            self.patente = self.patente.upper().replace('-', '').replace(' ', '')

    def __str__(self):
        return '%s (%s %s)' % (self.patente, self.marca, self.modelo)


class OrdenTrabajo(Marcas):
    """
    Orden de trabajo. Es la entidad principal del sistema y reemplaza al
    modelo de películas del ejemplo entregado en clases.
    """

    RECIBIDO = 'RE'
    DIAGNOSTICO = 'DI'
    ESPERA_REPUESTO = 'ER'
    REPARACION = 'RP'
    LISTO = 'LI'
    ENTREGADO = 'EN'

    ESTADOS = [
        (RECIBIDO, 'Recibido'),
        (DIAGNOSTICO, 'En diagnóstico'),
        (ESPERA_REPUESTO, 'Esperando repuesto'),
        (REPARACION, 'En reparación'),
        (LISTO, 'Listo'),
        (ENTREGADO, 'Entregado'),
    ]

    folio = models.CharField(max_length=12, unique=True, verbose_name='Folio')
    vehiculo = models.ForeignKey(
        Vehiculo,
        on_delete=models.PROTECT,
        related_name='ordenes',
        verbose_name='Vehículo',
    )
    motivo = models.CharField(max_length=256, verbose_name='Motivo de ingreso')
    kilometraje = models.PositiveIntegerField(verbose_name='Kilometraje')
    estado = models.CharField(
        max_length=2,
        choices=ESTADOS,
        default=RECIBIDO,
        verbose_name='Estado',
    )
    mecanico = models.CharField(max_length=120, verbose_name='Mecánico asignado')
    fecha_ingreso = models.DateField(verbose_name='Fecha de ingreso')
    foto = models.ImageField(
        upload_to='ordenes',
        blank=True,
        null=True,
        verbose_name='Foto del diagnóstico',
    )

    class Meta:
        verbose_name = 'Orden de trabajo'
        verbose_name_plural = 'Órdenes de trabajo'
        ordering = ['-fecha_ingreso', '-id']

    def __str__(self):
        return '%s - %s' % (self.folio, self.vehiculo.patente)

    # Los métodos de URL se mantienen igual que en el ejemplo entregado,
    # así la plantilla del listado no necesita construir rutas a mano.
    def get_detail_url(self):
        return reverse_lazy('taller:orden-detalle', kwargs={'pk': self.pk})

    def get_edit_url(self):
        return reverse_lazy('taller:orden-editar', kwargs={'pk': self.pk})

    def get_delete_url(self):
        return reverse_lazy('taller:orden-eliminar', kwargs={'pk': self.pk})
