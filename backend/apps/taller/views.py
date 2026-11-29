"""
Vistas de TallerControl.

Se mantienen las vistas basadas en funciones del ejemplo entregado en
clases, con el mismo orden y la misma protección por @login_required. Las
diferencias respecto del ejemplo están comentadas en cada vista.
"""
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import LoginForm, OrdenTrabajoForm
from .models import Cliente, OrdenTrabajo, Vehiculo


def log_in(request):
    """Ingreso al sistema. Es la página de inicio."""
    if request.user.is_authenticated:
        return redirect('taller:inicio')

    if request.method == 'POST':
        form = LoginForm(request.POST)
    else:
        form = LoginForm()
    context = {'message': None, 'form': form}

    if request.method == 'POST' and form.is_valid():
        # authenticate devuelve un objeto User si las credenciales son
        # válidas, y None si no lo son.
        user = authenticate(
            request,
            username=form.cleaned_data['username'],
            password=form.cleaned_data['password'],
        )
        if user is not None:
            if user.is_active:
                login(request, user)
                return redirect('taller:inicio')
            context['message'] = 'El usuario está desactivado.'
        else:
            context['message'] = 'Usuario o contraseña incorrecta.'
    return render(request, 'taller/login.html', context)


@require_POST
@login_required
def log_out(request):
    """
    Cierre de sesión.

    Se exige POST por la misma razón que en la eliminación: un GET no
    debería cambiar el estado del servidor. El ejemplo entregado cerraba
    la sesión con un enlace, es decir, con un GET.
    """
    logout(request)
    return redirect('taller:log-in')


@login_required
def orden_list(request):
    """
    Listado de órdenes de trabajo (la R de leer del CRUD).

    El ejemplo entregado hacía Movies.objects.all() sin más. Aquí se
    agrega búsqueda por patente o folio, filtro por estado, paginación y
    select_related para no repetir consultas por cada fila de la tabla.
    """
    ordenes = OrdenTrabajo.objects.select_related('vehiculo', 'vehiculo__cliente')

    buscar = request.GET.get('buscar', '').strip()
    if buscar:
        ordenes = ordenes.filter(
            Q(folio__icontains=buscar) | Q(vehiculo__patente__icontains=buscar)
        )

    estado = request.GET.get('estado', '')
    if estado:
        ordenes = ordenes.filter(estado=estado)

    paginador = Paginator(ordenes, 10)
    pagina = paginador.get_page(request.GET.get('pagina'))

    context = {
        'ordenes': pagina,
        'pagina': pagina,
        'buscar': buscar,
        'estado': estado,
        'estados': OrdenTrabajo.ESTADOS,
    }
    return render(request, 'taller/index.html', context)


@login_required
def orden_detail(request, pk):
    """Detalle de una orden de trabajo."""
    # El ejemplo usaba try/except con Http404. get_object_or_404 hace lo
    # mismo en una línea y es la forma recomendada por la documentación.
    orden = get_object_or_404(
        OrdenTrabajo.objects.select_related('vehiculo', 'vehiculo__cliente'),
        pk=pk,
    )
    return render(request, 'taller/detail.html', {'orden': orden})


@login_required
def orden_create(request):
    """Creación de una orden de trabajo (la C de crear del CRUD)."""
    # El ejemplo usaba request.POST or None, que con un POST vacío deja el
    # formulario sin enlazar y no muestra ningún error.
    if request.method == 'POST':
        form = OrdenTrabajoForm(request.POST, request.FILES)
        if form.is_valid():
            orden = form.save()
            return redirect(orden.get_detail_url())
    else:
        form = OrdenTrabajoForm()
    return render(request, 'taller/form.html', {'form': form, 'accion': 'Crear orden'})


@login_required
def orden_update(request, pk):
    """
    Edición de una orden de trabajo (la U de actualizar del CRUD).

    En el ejemplo entregado esta vista no recibía request.FILES, por lo
    que al editar un registro se perdía la imagen. Aquí sí se pasa.
    """
    orden = get_object_or_404(OrdenTrabajo, pk=pk)
    if request.method == 'POST':
        form = OrdenTrabajoForm(request.POST, request.FILES, instance=orden)
        if form.is_valid():
            form.save()
            return redirect(orden.get_detail_url())
    else:
        form = OrdenTrabajoForm(instance=orden)
    return render(
        request,
        'taller/form.html',
        {'form': form, 'accion': 'Guardar cambios', 'orden': orden},
    )


@login_required
def orden_delete(request, pk):
    """
    Eliminación de una orden de trabajo (la D de borrar del CRUD).

    El ejemplo entregado borraba el registro con un GET, es decir, con
    solo abrir el enlace. Aquí el GET muestra una pantalla de
    confirmación y el borrado ocurre recién con un POST protegido por
    CSRF.
    """
    orden = get_object_or_404(OrdenTrabajo, pk=pk)
    if request.method == 'POST':
        orden.delete()
        return redirect('taller:inicio')
    return render(request, 'taller/confirmar_eliminar.html', {'orden': orden})


@login_required
def cliente_list(request):
    """Listado del catálogo de clientes."""
    clientes = Cliente.objects.all()
    return render(request, 'taller/catalogos/cliente_list.html', {'clientes': clientes})


@login_required
def vehiculo_list(request):
    """Listado del catálogo de vehículos."""
    vehiculos = Vehiculo.objects.select_related('cliente')
    return render(
        request,
        'taller/catalogos/vehiculo_list.html',
        {'vehiculos': vehiculos},
    )
