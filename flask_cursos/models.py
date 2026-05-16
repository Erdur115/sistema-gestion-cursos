"""
models.py — Modelos de base de datos (User y Course)
"""

from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()


class User(UserMixin, db.Model):
    """Modelo de usuario con soporte de roles."""

    __tablename__ = "users"

    id         = db.Column(db.Integer, primary_key=True)
    username   = db.Column(db.String(80), nullable=False, unique=True)
    email      = db.Column(db.String(120), nullable=False, unique=True)
    password   = db.Column(db.String(256), nullable=False)
    # Roles: 'student' | 'teacher' | 'admin'
    role       = db.Column(db.String(20), nullable=False, default="student")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relación: un profesor puede tener muchos cursos
    courses = db.relationship("Course", back_populates="teacher", lazy="dynamic")

    # ── Helpers de rol ──────────────────────────────────────────────────────
    @property
    def is_admin(self) -> bool:
        return self.role == "admin"

    @property
    def is_teacher(self) -> bool:
        return self.role in ("teacher", "admin")

    @property
    def is_student(self) -> bool:
        return self.role == "student"

    def __repr__(self) -> str:
        return f"<User {self.username} [{self.role}]>"


class Course(db.Model):
    """Modelo de curso asociado a un profesor."""

    __tablename__ = "courses"

    id          = db.Column(db.Integer, primary_key=True)
    title       = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=True)
    category    = db.Column(db.String(80), nullable=True)
    duration    = db.Column(db.String(50), nullable=True)   # ej. "8 semanas"
    is_active   = db.Column(db.Boolean, default=True)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at  = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Clave foránea → users
    teacher_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    teacher    = db.relationship("User", back_populates="courses")

    def __repr__(self) -> str:
        return f"<Course {self.title}>"
