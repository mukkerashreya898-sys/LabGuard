
from datetime import datetime, timezone

from flask import Blueprint, request, jsonify

from database import db
from models import LoginSession, System


sessions_bp = Blueprint(
    "sessions",
    __name__,
    url_prefix="/api/sessions"
)


@sessions_bp.route("/<int:session_id>/logout", methods=["POST"])
def logout(session_id):
    session = db.session.get(LoginSession, session_id)

    if session is None:
        return jsonify({
            "success": False,
            "message": "Session not found"
        }), 404

    if session.status != "ACTIVE":
        return jsonify({
            "success": False,
            "message": "Session is already closed"
        }), 409

    system = db.session.get(System, session.system_id)

    session.logout_time = datetime.now(timezone.utc)
    session.status = "COMPLETED"
    session.shutdown_status = "PROPER"

    if system is not None:
        system.status = "FREE"
        system.current_student_id = None

    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Logout successful",
        "session_id": session.session_id,
        "status": session.status,
        "shutdown_status": session.shutdown_status,
        "logout_time": session.logout_time.isoformat()
    })


@sessions_bp.route("/active", methods=["GET"])
def active_sessions():
    sessions = LoginSession.query.filter_by(
        status="ACTIVE"
    ).all()

    result = []

    for session in sessions:
        system = db.session.get(System, session.system_id)

        result.append({
            "session_id": session.session_id,
            "student_id": session.student_id,
            "system_id": session.system_id,
            "system_name": system.system_name if system else None,
            "login_time": session.login_time.isoformat()
        })

    return jsonify({
        "success": True,
        "count": len(result),
        "sessions": result
    })


@sessions_bp.route("/<int:session_id>/choice", methods=["POST"])
def session_choice(session_id):
    data = request.get_json(silent=True) or {}

    action = data.get("action")
    student_id = data.get("student_id")

    if not isinstance(student_id, int) or isinstance(student_id, bool):
        return jsonify({
            "success": False,
            "message": "Invalid student ID"
        }), 400

    if action not in ("continue", "new"):
        return jsonify({
            "success": False,
            "message": "Invalid choice"
        }), 400

    session = db.session.get(LoginSession, session_id)

    if session is None:
        return jsonify({
            "success": False,
            "message": "Session not found"
        }), 404

    if session.student_id != student_id:
        return jsonify({
            "success": False,
            "message": "Invalid student"
        }), 403

    if session.status != "ACTIVE" or session.shutdown_status != "PROPER":
        return jsonify({
            "success": False,
            "message": "No previous session available"
        }), 409

    system = db.session.get(System, session.system_id)

    if system is None:
        return jsonify({
            "success": False,
            "message": "System not found"
        }), 404

    if system.status == "LOCKED":
        return jsonify({
            "success": False,
            "message": "System is locked. Contact administrator."
        }), 403

    if system.current_student_id not in (None, student_id):
        return jsonify({
            "success": False,
            "message": "System is already in use"
        }), 409

    if action == "continue":
        session.shutdown_status = None
        system.status = "ACTIVE"
        system.current_student_id = student_id
        selected_session = session

    else:
        session.status = "COMPLETED"
        session.logout_time = datetime.now(timezone.utc)

        selected_session = LoginSession(
            student_id=student_id,
            system_id=system.system_id,
            status="ACTIVE",
            shutdown_status=None
        )

        system.status = "ACTIVE"
        system.current_student_id = student_id

        db.session.add(selected_session)

    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Session choice successful",
        "session_id": selected_session.session_id,
        "login_time": selected_session.login_time.isoformat(),
        "action": action
    })
