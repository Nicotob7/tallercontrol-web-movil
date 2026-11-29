# TallerControl - version web y prototipo movil

TallerControl es una plataforma de gestion de ordenes de trabajo para un taller
de mantencion de camiones. El repositorio reune las dos piezas del proyecto:
el servicio web construido con Django, que ya esta operativo, y el prototipo de
la aplicacion movil, que por ahora solo resuelve la navegacion entre vistas.

Asignatura: APTC106 Taller de Desarrollo Web y Movil, Universidad Andres Bello.
Evaluacion: Semana 9, Sumativa 3, Propuesta y visualizacion al repositorio.
Integrantes: Luis Almarza Aguilera y Nicolas Tobar Gonzalez.

## Prototipo movil publicado

El prototipo movil queda publicado con GitHub Pages y se puede abrir sin
instalar nada, desde un telefono o desde un computador:

https://nicotob7.github.io/tallercontrol-web-movil/

Las vistas disponibles son ingreso, listado de ordenes, detalle de la orden,
formulario de orden, vehiculos, clientes y perfil. Se puede entrar directamente
a una vista agregando el nombre al final de la direccion, por ejemplo
`.../tallercontrol-web-movil/#detalle`.

## Estructura del repositorio

```
backend/    Servicio web TallerControl (Django 5.2)
docs/       Prototipo movil publicado en GitHub Pages
```

## Requisitos

- Python 3.10 o superior
- pip
- Git
- Un navegador actualizado (para el prototipo movil)

## Pasos para ejecutar el aplicativo en un sistema externo

Estos pasos estan escritos para alguien que recibe el repositorio en otro
computador y no participo del desarrollo.

1. Clonar el repositorio y entrar a la carpeta del servicio web:

   ```
   git clone https://github.com/Nicotob7/tallercontrol-web-movil.git
   cd tallercontrol-web-movil/backend
   ```

2. Crear y activar un entorno virtual.

   En Windows:

   ```
   python -m venv venv
   venv\Scripts\activate
   ```

   En Linux o macOS:

   ```
   python3 -m venv venv
   source venv/bin/activate
   ```

3. Instalar las dependencias declaradas en `requirements.txt`:

   ```
   pip install -r requirements.txt
   ```

4. Crear la base de datos. La migracion inicial ya viene incluida en el
   repositorio, asi que no hace falta generar migraciones nuevas:

   ```
   python manage.py migrate
   ```

5. Cargar los datos de prueba. Este comando crea el usuario de trabajo, tres
   clientes, cinco vehiculos y seis ordenes:

   ```
   python manage.py cargar_datos
   ```

6. Levantar el servidor de desarrollo:

   ```
   python manage.py runserver
   ```

7. Abrir `http://127.0.0.1:8000/` en el navegador e ingresar con el usuario
   `jefetaller` y la clave `taller2026`.

8. Para abrir el prototipo movil en el mismo computador, sin levantar el
   servidor de Django, basta con abrir el archivo `docs/index.html` en el
   navegador. Tambien se puede servir la carpeta completa:

   ```
   cd ../docs
   python -m http.server 8080
   ```

   y luego abrir `http://127.0.0.1:8080/`.

9. Para dejar el servicio accesible desde otro equipo de la misma red, hay que
   levantarlo en todas las interfaces y agregar la direccion del equipo a la
   lista de hosts permitidos en `backend/tallercontrol/settings.py`:

   ```
   python manage.py runserver 0.0.0.0:8000
   ```

## Pruebas

El servicio web incluye once pruebas automaticas que cubren las cuatro
operaciones del CRUD:

```
cd backend
python manage.py test
```

## Rutas del servicio web

| Ruta | Operacion |
|------|-----------|
| `/` | Ingreso al sistema |
| `/ordenes/` | Listado de ordenes con busqueda y paginacion |
| `/ordenes/crear/` | Crear orden |
| `/ordenes/<id>/` | Detalle de la orden |
| `/ordenes/<id>/editar/` | Actualizar orden |
| `/ordenes/<id>/eliminar/` | Eliminar orden con confirmacion |
| `/vehiculos/` | Catalogo de vehiculos |
| `/clientes/` | Catalogo de clientes |
| `/salir/` | Cierre de sesion |
| `/admin/` | Administrador de Django |

## Estado del prototipo movil

El prototipo responde a lo pedido para esta etapa: construye las vistas de la
aplicacion movil y resuelve las primeras interacciones de navegacion. No tiene
logica de negocio asociada. En concreto:

- La navegacion entre las siete vistas funciona, con barra inferior, boton de
  retroceso e historial propio.
- Los filtros por estado cambian de seleccion, pero todavia no filtran.
- Los formularios muestran los campos del modelo `OrdenTrabajo`, pero no
  guardan informacion.
- Los datos que se muestran son los mismos que carga el comando
  `cargar_datos` del servicio web, para que las dos piezas sean comparables.

## Licencia

Trabajo academico. Se publica para la revision de la asignatura APTC106.
