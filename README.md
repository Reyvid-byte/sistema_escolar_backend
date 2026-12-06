# Sistema Escolar - Backend (Django REST Framework)

API REST desarrollada con Django y Django REST Framework para la gestión de usuarios por rol (Administradores, Maestros y Alumnos), autenticación por token Bearer y estadísticas del sistema escolar.

## Enlace de producción

* **API en Render:** `https://<tu-servicio>.onrender.com` *(actualizar con la URL asignada tras desplegar en Render)*

## Ejecución en local

1. **Clonar el repositorio:**
   ```bash
   git clone <URL_DEL_REPOSITORIO>
   cd sistema_escolar_backend
   ```

2. **Crear y activar el entorno virtual (`venv`):**
   * En Windows (PowerShell):
     ```powershell
     python -m venv venv
     .\venv\Scripts\Activate.ps1
     ```
   * En Linux / macOS:
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

3. **Instalar dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configurar la base de datos local (MySQL):**
   Copia el archivo de ejemplo `my.cnf.example` a `my.cnf` y coloca tus credenciales locales:
   ```bash
   cp my.cnf.example my.cnf
   ```

5. **Ejecutar migraciones y levantar el servidor:**
   Con `DEBUG=True` (valor por defecto en local cuando no existen variables de entorno de producción):
   ```bash
   python manage.py migrate
   python manage.py runserver
   ```

## Despliegue en producción (Render + Neon PostgreSQL)

### Variables de entorno requeridas

| Variable | Descripción | Ejemplo / Valor esperado |
| :--- | :--- | :--- |
| `DJANGO_SECRET_KEY` | Clave secreta criptográfica de Django (obligatoria si `DEBUG=False`) | Cadena aleatoria segura |
| `DEBUG` | Activa o desactiva el modo depuración | `False` |
| `ALLOWED_HOSTS` | Dominios permitidos separados por coma (`RENDER_EXTERNAL_HOSTNAME` se agrega automáticamente) | `tu-servicio.onrender.com` |
| `DATABASE_URL` | Cadena de conexión PostgreSQL administrado en Neon (con SSL) | `postgresql://usuario:password@host/db?sslmode=require` |
| `CORS_ALLOWED_ORIGINS` | Orígenes frontend permitidos separados por coma (URL de Vercel) | `https://tu-frontend.vercel.app` |

### Comandos en Render

* **Build Command:**
  ```bash
  pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate
  ```
* **Start Command:**
  ```bash
  gunicorn sistema_escolar_backend.wsgi:application
  ```

## Credenciales de prueba

*(Completar con los usuarios creados tras cargar los datos iniciales en la base de datos de Neon en producción).*

| Rol | Correo / Usuario | Contraseña |
| :--- | :--- | :--- |
| Administrador | `<pendiente>` | `<pendiente>` |
| Maestro | `<pendiente>` | `<pendiente>` |
| Alumno | `<pendiente>` | `<pendiente>` |

## Uso ético de inteligencia artificial

En este proyecto se utilizaron **Gemini** y **Antigravity** únicamente como herramientas de apoyo para depuración de sincronización entre módulos, resolución de conflictos en el flujo de Git y revisión de la configuración de despliegue en producción. Todo el código entregado fue revisado, probado y comprendido en su totalidad por el autor.
