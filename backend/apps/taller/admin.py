from django.contrib import admin

from .models import Cliente, OrdenTrabajo, Vehiculo


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ('name', 'rut', 'telefono', 'correo')
    search_fields = ('name', 'rut')


@admin.register(Vehiculo)
class VehiculoAdmin(admin.ModelAdmin):
    list_display = ('patente', 'marca', 'modelo', 'anio', 'cliente')
    list_filter = ('marca',)
    search_fields = ('patente',)


@admin.register(OrdenTrabajo)
class OrdenTrabajoAdmin(admin.ModelAdmin):
    list_display = ('folio', 'vehiculo', 'estado', 'mecanico', 'fecha_ingreso')
    list_filter = ('estado',)
    search_fields = ('folio', 'vehiculo__patente')
