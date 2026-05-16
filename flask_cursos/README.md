# 🎓 CursosOnline — Sistema de Gestión de Cursos

Stack: **Flask · Flask-Login · SQLAlchemy · MySQL · Bootstrap 5 · Jinja2**

---

## Estructura del proyecto

```
flask_cursos/
├── app.py               ← Configuración principal y arranque
├── models.py            ← Modelos User y Course (SQLAlchemy)
├── routes.py            ← Rutas protegidas con @login_required + roles
├── requirements.txt
└── templates/
    ├── base.html        ← Layout Bootstrap 5 con sidebar dinámico
    ├── login.html
    ├── register.html
    ├── dashboard.html   ← Catálogo de cursos (todos los roles)
    ├── manage_courses.html ← CRUD para profesores/admin
    ├── course_form.html ← Formulario crear/editar curso
    └── admin.html       ← Panel de administración (roles + usuarios)
```

---

## Instalación rápida

### 1. Clonar / copiar el proyecto

```bash
cd flask_cursos
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Crear la base de datos en MySQL

```sql
CREATE DATABASE gestion_cursos CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 3. Configurar la conexión

Edita `app.py` (o usa variables de entorno):

```python
app.config["SQLALCHEMY_DATABASE_URI"] = (
    "mysql+pymysql://TU_USUARIO:TU_PASSWORD@localhost:3306/gestion_cursos"
)
```

O con variables de entorno:

```bash
export DATABASE_URL="mysql+pymysql://root:password@localhost:3306/gestion_cursos"
export SECRET_KEY="una-clave-segura-aqui"
```

### 4. Arrancar

```bash
python app.py
```

Al iniciar por primera vez se crean las tablas y el usuario **admin** automáticamente.

---

## Credenciales de prueba

| Rol   | Email               | Contraseña |
|-------|---------------------|------------|
| Admin | admin@cursos.com    | admin123   |

Desde el panel admin puedes ascender cualquier estudiante a profesor o admin.

---

## Roles y permisos

| Funcionalidad           | Estudiante | Profesor | Admin |
|-------------------------|:----------:|:--------:|:-----:|
| Ver catálogo            | ✅         | ✅       | ✅    |
| Crear curso             | ❌         | ✅       | ✅    |
| Editar/Eliminar curso   | ❌         | Solo propios | ✅ |
| Panel de administración | ❌         | ❌       | ✅    |
| Cambiar roles           | ❌         | ❌       | ✅    |
| Eliminar usuarios       | ❌         | ❌       | ✅    |

---

## Decisiones de diseño

- **`role_required(*roles)`** — decorador reutilizable que encadena `@login_required`
  para mantener las rutas limpias.
- **Propiedad `is_admin / is_teacher`** en el modelo `User` para simplificar los
  condicionales en plantillas Jinja2.
- **PyMySQL** como driver puro-Python (no requiere cliente MySQL instalado).
- **Modal de confirmación** antes de borrar cursos y usuarios para evitar
  eliminaciones accidentales.
