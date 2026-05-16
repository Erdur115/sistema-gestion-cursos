"""
routes.py — Rutas protegidas con @login_required y verificación de roles
"""

from functools import wraps
from flask import (
    Blueprint, render_template, redirect, url_for,
    flash, request
)
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Course

main_bp = Blueprint("main", __name__)


# ══════════════════════════════════════════════════════════════════════════════
# Decoradores de rol
# ══════════════════════════════════════════════════════════════════════════════

def role_required(*roles):
    """Decorador que exige que el usuario tenga uno de los roles indicados."""
    def decorator(f):
        @wraps(f)
        @login_required
        def decorated(*args, **kwargs):
            if current_user.role not in roles:
                flash("No tienes permiso para acceder a esta sección.", "danger")
                return redirect(url_for("main.dashboard"))
            return f(*args, **kwargs)
        return decorated
    return decorator


# ══════════════════════════════════════════════════════════════════════════════
# Autenticación
# ══════════════════════════════════════════════════════════════════════════════

@main_bp.route("/")
def index():
    return redirect(url_for("main.dashboard"))


@main_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email    = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm  = request.form.get("confirm_password", "")

        # Validaciones básicas
        if not username or not email or not password:
            flash("Todos los campos son obligatorios.", "warning")
        elif password != confirm:
            flash("Las contraseñas no coinciden.", "warning")
        elif User.query.filter_by(email=email).first():
            flash("Ya existe una cuenta con ese correo.", "danger")
        elif User.query.filter_by(username=username).first():
            flash("Ese nombre de usuario ya está en uso.", "danger")
        else:
            user = User(
                username=username,
                email=email,
                password=generate_password_hash(password),
                role="student",
            )
            db.session.add(user)
            db.session.commit()
            flash("¡Cuenta creada! Ahora puedes iniciar sesión.", "success")
            return redirect(url_for("main.login"))

    return render_template("register.html")


@main_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))

    if request.method == "POST":
        email    = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        remember = bool(request.form.get("remember"))

        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            login_user(user, remember=remember)
            next_page = request.args.get("next")
            flash(f"Bienvenido, {user.username}!", "success")
            return redirect(next_page or url_for("main.dashboard"))
        else:
            flash("Credenciales incorrectas. Intenta de nuevo.", "danger")

    return render_template("login.html")


@main_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Has cerrado sesión correctamente.", "info")
    return redirect(url_for("main.login"))


# ══════════════════════════════════════════════════════════════════════════════
# Dashboard — accesible para todos los roles
# ══════════════════════════════════════════════════════════════════════════════

@main_bp.route("/dashboard")
@login_required
def dashboard():
    courses = Course.query.filter_by(is_active=True).order_by(Course.created_at.desc()).all()
    return render_template("dashboard.html", courses=courses)


# ══════════════════════════════════════════════════════════════════════════════
# Gestión de Cursos — Profesores y Admins
# ══════════════════════════════════════════════════════════════════════════════

@main_bp.route("/courses/manage")
@role_required("teacher", "admin")
def manage_courses():
    if current_user.is_admin:
        courses = Course.query.order_by(Course.created_at.desc()).all()
    else:
        courses = Course.query.filter_by(teacher_id=current_user.id)\
                              .order_by(Course.created_at.desc()).all()
    return render_template("manage_courses.html", courses=courses)


@main_bp.route("/courses/create", methods=["GET", "POST"])
@role_required("teacher", "admin")
def create_course():
    if request.method == "POST":
        title       = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        category    = request.form.get("category", "").strip()
        duration    = request.form.get("duration", "").strip()

        if not title:
            flash("El título del curso es obligatorio.", "warning")
        else:
            course = Course(
                title=title,
                description=description,
                category=category,
                duration=duration,
                teacher_id=current_user.id,
            )
            db.session.add(course)
            db.session.commit()
            flash(f'Curso "{title}" creado exitosamente.', "success")
            return redirect(url_for("main.manage_courses"))

    return render_template("course_form.html", course=None, action="Crear")


@main_bp.route("/courses/<int:course_id>/edit", methods=["GET", "POST"])
@role_required("teacher", "admin")
def edit_course(course_id: int):
    course = Course.query.get_or_404(course_id)

    # Solo el dueño del curso o el admin puede editarlo
    if course.teacher_id != current_user.id and not current_user.is_admin:
        flash("No puedes editar un curso que no es tuyo.", "danger")
        return redirect(url_for("main.manage_courses"))

    if request.method == "POST":
        course.title       = request.form.get("title", "").strip() or course.title
        course.description = request.form.get("description", "").strip()
        course.category    = request.form.get("category", "").strip()
        course.duration    = request.form.get("duration", "").strip()
        course.is_active   = bool(request.form.get("is_active"))
        db.session.commit()
        flash("Curso actualizado correctamente.", "success")
        return redirect(url_for("main.manage_courses"))

    return render_template("course_form.html", course=course, action="Editar")


@main_bp.route("/courses/<int:course_id>/delete", methods=["POST"])
@role_required("teacher", "admin")
def delete_course(course_id: int):
    course = Course.query.get_or_404(course_id)

    if course.teacher_id != current_user.id and not current_user.is_admin:
        flash("No puedes eliminar un curso que no es tuyo.", "danger")
        return redirect(url_for("main.manage_courses"))

    title = course.title
    db.session.delete(course)
    db.session.commit()
    flash(f'Curso "{title}" eliminado.', "info")
    return redirect(url_for("main.manage_courses"))


# ══════════════════════════════════════════════════════════════════════════════
# Panel de Administración
# ══════════════════════════════════════════════════════════════════════════════

@main_bp.route("/admin")
@role_required("admin")
def admin_panel():
    users   = User.query.order_by(User.created_at.desc()).all()
    courses = Course.query.order_by(Course.created_at.desc()).all()
    return render_template("admin.html", users=users, courses=courses)


@main_bp.route("/admin/users/<int:user_id>/role", methods=["POST"])
@role_required("admin")
def change_role(user_id: int):
    user     = User.query.get_or_404(user_id)
    new_role = request.form.get("role")

    valid_roles = ("student", "teacher", "admin")
    if new_role not in valid_roles:
        flash("Rol inválido.", "danger")
        return redirect(url_for("main.admin_panel"))

    if user.id == current_user.id:
        flash("No puedes cambiar tu propio rol.", "warning")
        return redirect(url_for("main.admin_panel"))

    old_role  = user.role
    user.role = new_role
    db.session.commit()
    flash(f'Rol de {user.username} cambiado de "{old_role}" → "{new_role}".', "success")
    return redirect(url_for("main.admin_panel"))


@main_bp.route("/admin/users/<int:user_id>/delete", methods=["POST"])
@role_required("admin")
def delete_user(user_id: int):
    user = User.query.get_or_404(user_id)

    if user.id == current_user.id:
        flash("No puedes eliminar tu propia cuenta.", "warning")
        return redirect(url_for("main.admin_panel"))

    # Elimina los cursos del usuario primero (cascade manual)
    Course.query.filter_by(teacher_id=user.id).delete()
    db.session.delete(user)
    db.session.commit()
    flash(f"Usuario {user.username} eliminado.", "info")
    return redirect(url_for("main.admin_panel"))
