from datetime import datetime, timezone
from werkzeug.security import generate_password_hash, check_password_hash

from database import db


class Admin(db.Model):
    __tablename__ = "admins"

    admin_id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Student(db.Model):
    __tablename__ = "students"

    student_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    assigned_system_id = db.Column(db.Integer, nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class System(db.Model):
    __tablename__ = "systems"

    system_id = db.Column(db.Integer, primary_key=True)
    system_name = db.Column(db.String(100), unique=True, nullable=False)
    status = db.Column(db.String(30), default="FREE", nullable=False)

    current_student_id = db.Column(db.Integer, nullable=True)
    locked_reason = db.Column(db.String(255), nullable=True)
    locked_at = db.Column(db.DateTime, nullable=True)
    last_heartbeat = db.Column(db.DateTime, nullable=True)


class LoginSession(db.Model):
    __tablename__ = "login_sessions"

    session_id = db.Column(db.Integer, primary_key=True)

    student_id = db.Column(
        db.Integer,
        db.ForeignKey("students.student_id"),
        nullable=False
    )

    system_id = db.Column(
        db.Integer,
        db.ForeignKey("systems.system_id"),
        nullable=False
    )

    login_time = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    logout_time = db.Column(db.DateTime, nullable=True)

    status = db.Column(
        db.String(30),
        default="ACTIVE",
        nullable=False
    )

    shutdown_status = db.Column(
        db.String(30),
        nullable=True
    )


class SystemLock(db.Model):
    __tablename__ = "system_locks"

    lock_id = db.Column(db.Integer, primary_key=True)

    system_id = db.Column(
        db.Integer,
        db.ForeignKey("systems.system_id"),
        nullable=False
    )

    locked_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    reason = db.Column(db.String(255), nullable=False)

    unlocked_at = db.Column(db.DateTime, nullable=True)

    unlocked_by_admin = db.Column(db.Integer, nullable=True)

    status = db.Column(
        db.String(30),
        default="LOCKED",
        nullable=False
    )