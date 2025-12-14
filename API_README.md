# API REST - PreICFES Backend

## 🚀 Instalación y Configuración

### 1. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 2. Aplicar migraciones (si es necesario)

```bash
python manage.py makemigrations
python manage.py migrate
```

### 3. Iniciar el servidor

```bash
python manage.py runserver
```

El servidor estará disponible en: `http://localhost:8000`

---

## 📚 Documentación Interactiva

Una vez que el servidor esté corriendo, puedes acceder a:

- **Swagger UI (Interfaz interactiva)**: http://localhost:8000/api/docs/
- **ReDoc (Documentación detallada)**: http://localhost:8000/api/redoc/
- **Schema OpenAPI (JSON)**: http://localhost:8000/api/schema/

---

## 🔐 Autenticación

La API usa **JWT (JSON Web Tokens)** para autenticación.

### Obtener Token:

```bash
curl -X POST http://localhost:8000/usuarios/api/token/ \
  -H "Content-Type: application/json" \
  -d '{"username":"tu_usuario","password":"tu_contraseña"}'
```

**Respuesta**:
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

### Usar el Token:

Incluir en cada request protegido:

```bash
curl -X GET http://localhost:8000/academico/api/alumnos/ \
  -H "Authorization: Bearer {tu_access_token}"
```

---

## 📋 Endpoints Principales

### **Módulo Académico**

- `/academico/api/alumnos/` - Gestión de alumnos
- `/academico/api/grupos/` - Gestión de grupos
- `/academico/api/clases/` - Gestión de clases
- `/academico/api/materias/` - Gestión de materias
- `/academico/api/asistencias/` - Registro de asistencias
- `/academico/api/notas/` - Registro de notas
- `/academico/api/inasistencias/` - Registro de inasistencias

### **Módulo Cartera**

- `/cartera/api/deudas/` - Gestión de deudas
- `/cartera/api/cuotas/` - Gestión de cuotas
- `/cartera/api/acuerdos-pago/` - Acuerdos de pago
- `/cartera/api/egresos/` - Registro de egresos
- `/cartera/api/metas-recaudo/` - Metas de recaudo

### **Módulo Usuarios**

- `/usuarios/api/usuarios/` - Gestión de usuarios
- `/usuarios/api/token/` - Obtener token JWT
- `/usuarios/api/token/refresh/` - Refrescar token

---

## 🔍 Características Destacadas

### Búsqueda y Filtros

```bash
# Buscar alumnos por nombre o identificación
GET /academico/api/alumnos/?search=Juan

# Ordenar clases por fecha descendente
GET /academico/api/clases/?ordering=-fecha

# Filtrar cuotas vencidas
GET /cartera/api/cuotas/vencidas/
```

### Acciones Personalizadas

```bash
# Generar cuotas automáticamente
POST /cartera/api/deudas/{id}/generar_cuotas/

# Registrar pago en cuota
POST /cartera/api/cuotas/{id}/registrar_pago/

# Marcar clase como vista
POST /academico/api/clases/{id}/marcar_vista/

# Obtener clases de hoy
GET /academico/api/clases/hoy/

# Obtener alumnos becados
GET /academico/api/alumnos/becados/
```

---

## 🛠️ Desarrollo

### Estructura del Proyecto

```
backend/
├── academico/          # Módulo académico
│   ├── api_views.py   # ViewSets de la API
│   ├── serializers.py # Serializers DRF
│   └── ...
├── cartera/           # Módulo de cartera
│   ├── api_views.py   # ViewSets de la API
│   ├── serializers.py # Serializers DRF
│   └── ...
├── usuarios/          # Módulo de usuarios
│   ├── api_views.py   # ViewSets de la API
│   ├── serializers.py # Serializers DRF
│   └── ...
└── preicfes/          # Configuración principal
    ├── settings.py    # Configuración Django
    └── urls.py        # URLs principales
```

### Tecnologías Utilizadas

- **Django 5.1.3** - Framework web
- **Django REST Framework 3.15.2** - API REST
- **SimpleJWT 5.3.1** - Autenticación JWT
- **drf-spectacular 0.27.2** - Documentación OpenAPI
- **django-cors-headers 4.3.1** - CORS

---

## 📖 Documentación Completa

Ver archivo `API_DOCUMENTATION.md` para documentación detallada con:
- Todos los endpoints disponibles
- Ejemplos de uso
- Parámetros requeridos
- Códigos de respuesta
- Casos de uso comunes

---

## ⚙️ Configuración Adicional

### CORS (Configurado en producción)

Actualmente está configurado `CORS_ALLOW_ALL_ORIGINS = True` para desarrollo.

**Para producción**, editar `preicfes/settings.py`:

```python
CORS_ALLOW_ALL_ORIGINS = False
CORS_ALLOWED_ORIGINS = [
    "https://tu-dominio-frontend.com",
    "https://app.tudominio.com",
]
```

### JWT Settings

Configuración actual en `settings.py`:

```python
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=60),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=1),
}
```

---

## 📝 Notas Importantes

1. **Todos los endpoints requieren autenticación** excepto `/usuarios/api/token/`
2. Los tokens de acceso expiran en **60 minutos**
3. Los tokens de refresco expiran en **1 día**
4. La documentación Swagger UI permite probar la API directamente desde el navegador
5. En producción, cambiar `DEBUG = False` y configurar `ALLOWED_HOSTS` correctamente

---

## 🧪 Testing con Swagger UI

1. Ir a http://localhost:8000/api/docs/
2. Click en "Authorize" (botón con candado)
3. Ingresar: `Bearer {tu_access_token}`
4. Ahora puedes probar cualquier endpoint desde la interfaz

---

## 📞 Comandos Útiles

```bash
# Crear superusuario
python manage.py createsuperuser

# Ver todas las URLs del proyecto
python manage.py show_urls  # (requiere django-extensions)

# Validar el proyecto
python manage.py check

# Ejecutar shell con Django
python manage.py shell
```

---

## 🎯 Próximos Pasos

Una vez que la API esté funcionando:

1. ✅ Verificar que todos los endpoints respondan correctamente
2. ✅ Probar autenticación JWT
3. ✅ Revisar documentación en Swagger
4. 🔜 Desarrollar frontend que consuma esta API
5. 🔜 Configurar HTTPS para producción
6. 🔜 Implementar rate limiting
7. 🔜 Agregar tests automatizados
