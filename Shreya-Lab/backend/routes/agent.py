
from datetime import datetime, timezone

from flask import Blueprint, current_app, jsonify, request

from database import db
from models import LoginSession, System, SystemLock


agent_bp = Blueprint(
    "agent",
    __name__,
    url_prefix="/api/agent"
)


def utc_now():
    return datetime.now(timezone.utc)


@agent_bp.post("/startup/<int:system_id>")
def report_startup(system_id):

    supplied_token = request.headers.get("X-LabGuard-Token", "")
    expected_token = current_app.config.get("AGENT_TOKEN", "")

    if not expected_token or supplied_token != expected_token:
        return jsonify(
            success=False,
            message="Unauthorized agent"
        ), 401

    system = System.query.get(system_id)

    if system is None:
        return jsonify(
            success=False,
            message="System not found"
        ), 404

    interrupted = LoginSession.query.filter_by(
        system_id=system_id,
        status="ACTIVE"
    ).order_by(
        LoginSession.login_time.desc()
    ).first()

    if interrupted is None:
        return jsonify(
            success=True,
            message="No interrupted session found",
            locked=False
        )

    if interrupted.shutdown_status == "PROPER":
        return jsonify(
            success=True,
            message="Previous session ended properly",
            locked=False,
            shutdown_status="PROPER",
            session_id=interrupted.session_id
        )

    now = utc_now()

    interrupted.status = "IMPROPER"
    interrupted.shutdown_status = "IMPROPER"
    interrupted.logout_time = now

    system.status = "LOCKED"
    system.locked_reason = "Unexpected shutdown detected"
    system.locked_at = now
    system.current_student_id = None

    db.session.add(
        SystemLock(
            system_id=system_id,
            reason=system.locked_reason,
            status="LOCKED"
        )
    )

    db.session.commit()

    return jsonify(
        success=True,
        message="Unexpected shutdown detected. System locked.",
        locked=True,
        session_id=interrupted.session_id
    )


@agent_bp.post("/shutdown/<int:system_id>")
def report_proper_shutdown(system_id):

    supplied_token = request.headers.get("X-LabGuard-Token", "")
    expected_token = current_app.config.get("AGENT_TOKEN", "")

    if not expected_token or supplied_token != expected_token:
        return jsonify(
            success=False,
            message="Unauthorized agent"
        ), 401

    system = System.query.get(system_id)

    if system is None:
        return jsonify(
            success=False,
            message="System not found"
        ), 404

    active_session = LoginSession.query.filter_by(
        system_id=system_id,
        status="ACTIVE"
    ).order_by(
        LoginSession.login_time.desc()
    ).first()

    if active_session is None:
        return jsonify(
            success=True,
            message="No active session to save"
        )

    active_session.shutdown_status = "PROPER"

    db.session.commit()

    print(
        "PROPER SHUTDOWN SAVED:",
        active_session.session_id
    )

    return jsonify(
        success=True,
        message="Proper shutdown recorded",
        shutdown_status="PROPER",
        session_id=active_session.session_id
    )
