"""
Rutas de la aplicacion del taller.

Se mantiene la estructura del ejemplo entregado en clases, con una lista
de rutas del recurso principal incluida dentro de un prefijo. El cambio
es que se usa path() en lugar de url(), porque url() quedo obsoleto y fue
eliminado en Django 4.
"""
from django.urls import include, path

from apps.taller import views

app_name = 'taller'

ordenes_patterns = [
    path('', views.orden_list, name='inicio'),
    path('crear/', views.orden_create, name='orden-crear'),
    path('<int:pk>/', views.orden_detail, name='orden-detalle'),
    path('<int:pk>/editar/', views.orden_update, name='orden-editar'),
    path('<int:pk>/eliminar/', views.orden_delete, name='orden-eliminar'),
]

urlpatterns = [
    path('', views.log_in, name='log-in'),
    path('salir/', views.log_out, name='log-out'),
    path('clientes/', views.cliente_list, name='cliente-lista'),
    path('vehiculos/', views.vehiculo_list, name='vehiculo-lista'),
    path('ordenes/', include(ordenes_patterns)),
]
