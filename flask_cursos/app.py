"""
app.py — Configuración principal de la aplicación Flask
Sistema de Gestión de Cursos en Línea
"""

from flask import Flask, render_template
from flask_login import LoginManager
from models import db, User
from routes import main_bp
import os

# ── FORZAR RUTAS EXACTAS ──────────────────────────────────────────────────
# Usamos la ruta literal que me proporcionaste para asegurar la conexión
app = Flask(__name__, 
            template_folder=r"C:\codigo\inter\python\flask_cursos\templates",
            static_folder=r"C:\codigo\inter\python\flask_cursos\static")

app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "clave-secreta-dev-2024")

# MySQL — Configurado sin contraseña para tu Localhost
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
    "DATABASE_URL",
    "mysql+pymysql://root:@127.0.0.1:3306/gestion_cursos"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# ── Inicializar extensiones ──────────────────────────────────────────────────
db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = "main.login"
login_manager.login_message = "Por favor inicia sesión para continuar."
login_manager.login_message_category = "warning"

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ── Ruta de Diagnóstico (Entra aquí para verificar) ──────────────────────────
@app.route('/test')
def debug_info():
    t_path = app.template_folder
    index_path = os.path.join(t_path, 'index.html')
    exists = os.path.exists(index_path)
    return f"""
    <h3>Diagnóstico de Rutas</h3>
    <b>Carpeta configurada:</b> {t_path} <br>
    <b>Buscando archivo en:</b> {index_path} <br>
    <b>¿Encontrado?:</b> {'<span style="color:green">✅ SÍ</span>' if exists else '<span style="color:red">❌ NO</span>'}
    """

# ── Registrar Blueprint ──────────────────────────────────────────────────────
app.register_blueprint(main_bp)

# ── Crear tablas + usuario admin por defecto ─────────────────────────────────
with app.app_context():
    db.create_all()

    if not User.query.filter_by(email="admin@cursos.com").first():
        from werkzeug.security import generate_password_hash
        admin = User(
            username="admin",
            email="admin@cursos.com",
            password=generate_password_hash("admin123"),
            role="admin",
        )
        db.session.add(admin)
        db.session.commit()
        print("✅ Usuario admin creado → admin@cursos.com / admin123")

if __name__ == "__main__":
    app.run(debug=True)
