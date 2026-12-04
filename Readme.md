# PlanGym

PlanGym es una aplicación web desarrollada con Flask que permite a los usuarios organizar sus entrenamientos, crear rutinas personalizadas y llevar un seguimiento de su actividad física mediante un calendario.

## Índice

* [Funcionalidades](#funcionalidades)
* [Tecnologías utilizadas](#tecnologías-utilizadas)
* [Estructura del proyecto](#estructura-del-proyecto)
* [Base de datos](#base-de-datos)
* [Ejecución local](#ejecución-local)
* [Despliegue con Docker](#despliegue-con-docker)
* [Uso básico](#uso-básico)
* [Tests](#tests)
* [Problemas encontrados](#problemas-encontrados)
* [Mejoras futuras](#mejoras-futuras)
* [Autor](#autor)

## Funcionalidades

* Registro e inicio de sesión de usuarios.
* Creación, edición, activación y eliminación de rutinas.
* Asignación de ejercicios a distintos días de la semana.
* Consulta de ejercicios mediante la API de wger.
* Ejercicios locales de respaldo en caso de fallo de la API.
* Calendario para marcar entrenamientos realizados.
* Cálculo de rachas de entrenamiento.
* Registro diario de series, repeticiones y peso para los ejercicios del entrenamiento actual.
* Perfil de usuario con modificación de datos personales.
* Búsqueda, filtro por estado, orden y paginación de rutinas.

## Tecnologías utilizadas

* Python
* Flask
* SQLAlchemy
* SQLite
* HTML
* CSS
* JavaScript
* API de wger
* Docker
* unittest

## Estructura del proyecto

```text
app/
├── client/
├── database/
├── models/
├── repositories/
├── routes/
├── services/
├── static/
├── templates/
└── tests/
```

* **routes**: rutas y controladores Flask.
* **services**: lógica de negocio.
* **repositories**: acceso a datos.
* **models**: modelos de base de datos.
* **templates**: vistas HTML.
* **static**: recursos CSS y JavaScript.
* **client**: integración con APIs externas.

## Base de datos

La aplicación utiliza SQLite mediante SQLAlchemy para almacenar la información. Se eligió para
esta entrega académica porque permite ejecutar y demostrar PlanGym sin administrar un servidor
de base de datos separado. El volumen de Docker conserva el archivo de datos. SQLite es adecuado
para este alcance de demostración; si PlanGym evolucionara a un servicio con mayor concurrencia,
se valoraría migrar a MySQL. La decisión se justifica por el alcance y el modo de despliegue, no
porque SQLite sea equivalente a MySQL en todos los escenarios.

El esquema contiene seis tablas: `usuarios`, `rutinas`, `rutina_ejercicios`,
`registros_ejercicios`, `dias_completados` y `dias_descartados`. El detalle de dependencias y
normalización está en `Normalizacion`; el modelo físico de SQLite está en
`app/database/schema.sql`.

Si ya existe `data/plangym.db` de una versión anterior, migrar antes de ejecutar la versión
actualizada. El script crea una copia `data/plangym.db.bak` y conserva los registros:

```bash
python app/database/migrate_normalize_registros.py
```

## Ejecución local

### Requisitos previos

* Git para clonar el repositorio.
* Python 3.12 recomendado para la ejecución local.
* Un navegador web moderno para probar la aplicación.
* Docker Desktop con Docker Compose (opcional, para el despliegue en contenedor).

Las dependencias de Python se encuentran en `app/requirements.txt`: Flask, Flask-SQLAlchemy, Flask-Session, Werkzeug y requests, con sus versiones fijadas en ese archivo.

### Clonar el repositorio

```bash
git clone https://github.com/Yag0lc/PlanGym.git
cd PlanGym
```

Instalar dependencias:

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
pip install -r app/requirements.txt
```

Ejecutar la aplicación:

```bash
# PowerShell: $env:PLANGYM_SECRET_KEY = 'una-clave-larga-aleatoria'
# Linux/macOS: export PLANGYM_SECRET_KEY='una-clave-larga-aleatoria'
python app/main.py
```

La aplicación genera una clave temporal si `PLANGYM_SECRET_KEY` no está definida. Para mantener
sesiones entre reinicios y para cualquier despliegue, define la variable con una clave privada y
no la guardes en el repositorio. El modo debug está desactivado.

Acceder desde el navegador:

```text
http://localhost:8080
```

La primera ejecución crea la base de datos SQLite en `data/plangym.db`. La consulta de ejercicios usa la API pública de wger y dispone de ejercicios locales de respaldo.

El cliente consulta `https://wger.de/api/v2/exerciseinfo/` directamente, con un timeout de 10 segundos y caché de 60 segundos. Por defecto no hereda `HTTP_PROXY`/`HTTPS_PROXY` del proceso, ya que un proxy heredado que no esté disponible impediría acceder a wger. Si la red necesita un proxy del sistema, define `PLANGYM_WGER_USE_SYSTEM_PROXY=1` antes de iniciar la aplicación. Los errores HTTP y de conexión quedan registrados en el log del servidor; si wger no está disponible, se muestran los ejercicios locales de respaldo.

Antes de iniciar una base ya existente, ejecuta la migración explicada en el apartado de base de datos. Para crear una cuenta y una rutina de demostración en una base vacía, define una contraseña no compartida y ejecuta el script:

```bash
# PowerShell: $env:PLANGYM_DEMO_PASSWORD = 'tu-clave-de-demostracion'
# Linux/macOS: export PLANGYM_DEMO_PASSWORD='tu-clave-de-demostracion'
python app/database/seed_demo.py
```

## Uso básico

1. Abre la aplicación en `http://localhost:8080` y crea una cuenta.
2. Inicia sesión y crea una rutina.
3. Añade ejercicios y asígnalos a los días de entrenamiento.
4. Usa el calendario para marcar las sesiones completadas.
5. Cuando el registro de actividad esté habilitado en la versión que estés probando, guarda las series, repeticiones y peso del entrenamiento.

## Despliegue con Docker

Abre Docker Desktop y espera a que indique que el motor está en marcha. Desde una terminal situada en la carpeta que contiene `docker-compose.yml`, construye la imagen e inicia la aplicación:

```powershell
docker compose up --build
```

Deja la terminal abierta mientras uses la aplicación. Cuando aparezca que el contenedor está en marcha, abre en el navegador:

```text
http://localhost:8080
```

En Windows PowerShell, si `docker compose` no funciona porque el comando `docker` no se reconoce o no ejecuta Docker, usa la ruta completa del ejecutable (ajústala si Docker está instalado en otra ubicación):

```powershell
& "C:\Program Files\Docker\Docker\resources\bin\docker.exe" compose up --build
```

Para detener la aplicación, pulsa `Ctrl + C` en la terminal donde está ejecutándose. También puedes detener los contenedores desde una terminal en la misma carpeta:

```powershell
docker compose down
```

Si usaste la ruta completa para iniciar Docker y el comando corto tampoco funciona al detenerlo, ejecuta:

```powershell
& "C:\Program Files\Docker\Docker\resources\bin\docker.exe" compose down
```

## Tests

Ejecutar los tests:

```bash
python -m unittest discover -s app/tests
```

Actualmente el proyecto incluye 20 pruebas automatizadas.

Las pruebas automatizadas se ejecutan con `unittest`, incluido en Python. Para la comprobación manual basta con un navegador web; se puede crear una cuenta, iniciar sesión y recorrer las funciones disponibles.

La colección `postman/PlanGym_postman.json` contiene ejemplos de las rutas principales. Las sesiones
se mantienen mediante las cookies de respuesta de Flask. El esquema y el modelo EER se documentan en
`app/database/schema.sql`, `Normalizacion` y `PlanGym_entidad.png`. La guía de estilos actual está en
`Guia_Estilos_PlanGym.md`.

## Problemas encontrados

Durante el desarrollo surgieron algunos problemas:

* Traducciones incompletas en la API de wger.
* Ejercicios sin imágenes disponibles.
* Reestructuración del sistema de rutinas para organizarlas por días.
* Gestión de sesiones y persistencia de datos.
* Configuración y despliegue mediante Docker.

## Mejoras futuras

* Estadísticas más avanzadas.
* Buscador de ejercicios.
* Mayor cobertura de tests.

## Autor

Yago López
