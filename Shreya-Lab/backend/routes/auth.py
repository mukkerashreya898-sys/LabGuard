
from flask import Blueprint, request, jsonify

from database import db
from models import Admin, Student, System, LoginSession


auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.route("/admin/login", methods=["POST"])
def admin_login():

    data = request.get_json() or {}

    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({
            "success": False,
            "message": "Username and password are required"
        }), 400

    admin = Admin.query.filter_by(username=username).first()

    if not admin or not admin.check_password(password):
        return jsonify({
            "success": False,
            "message": "Invalid admin credentials"
        }), 401

    return jsonify({
        "success": True,
        "role": "ADMIN",
        "admin_id": admin.admin_id,
        "username": admin.username
    })


@auth_bp.route("/student/login", methods=["POST"])
def student_login():

    data = request.get_json() or {}

    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({
            "success": False,
            "message": "Username and password are required"
        }), 400

    student = Student.query.filter_by(username=username).first()

    if not student or not student.check_password(password):
        return jsonify({
            "success": False,
            "message": "Invalid student credentials"
        }), 401

    system = System.query.get(student.assigned_system_id)

    if not system:
        return jsonify({
            "success": False,
            "message": "Assigned system not found"
        }), 404

    if system.status == "LOCKED":
        return jsonify({
            "success": False,
            "message": "This system is locked. Contact the administrator.",
            "system_id": system.system_id
        }), 403

    if system.status == "ACTIVE":

        previous_session = LoginSession.query.filter_by(
            student_id=student.student_id,
            system_id=system.system_id,
            status="ACTIVE",
            shutdown_status="PROPER"
        ).order_by(LoginSession.login_time.desc()).first()

        if previous_session:
            return jsonify({
                "success": True,
                "requires_session_choice": True,
                "message": "Previous session found",
                "student": {
                    "student_id": student.student_id,
                    "name": student.name,
                    "username": student.username
                },
                "system": {
                    "system_id": system.system_id,
                    "system_name": system.system_name
                },
                "session_id": previous_session.session_id,
                "login_time": previous_session.login_time.isoformat()
            })

        return jsonify({
            "success": False,
            "message": "This system is already in use."
        }), 409

    login_session = LoginSession(
        student_id=student.student_id,
        system_id=system.system_id,
        status="ACTIVE",
        shutdown_status=None
    )

    system.status = "ACTIVE"
    system.current_student_id = student.student_id

    db.session.add(login_session)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Login successful",
        "student": {
            "student_id": student.student_id,
            "name": student.name,
            "username": student.username
        },
        "system": {
            "system_id": system.system_id,
            "system_name": system.system_name
        },
        "session_id": login_session.session_id,
        "login_time": login_session.login_time.isoformat()
    })
