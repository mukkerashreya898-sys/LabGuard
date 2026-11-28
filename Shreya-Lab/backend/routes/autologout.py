from datetime import datetime, timezone

from flask import Blueprint, current_app, jsonify, request
from database import db
from models import LoginSession, System, SystemLock

agent_bp = Blueprint(
    "agent",
    __name__,
    url_prefix="/api/agent"
)

@agent_bp.route("/startup/<int:system_id>", methods=["POST"])
def report_startup(system_id):

    token = request.headers.get("X-LabGuard-Token", "")
    expected = current_app.config.get("AGENT_TOKEN", "")

    if not expected or token != expected:
        return jsonify(success=False, message="Unauthorized"), 401

    system = System.query.get(system_id)

    if not system:
        return jsonify(success=False, message="System not found"), 404

    session = LoginSession.query.filter_by(
        system_id=system_id,
        status="ACTIVE"
    ).order_by(LoginSession.login_time.desc()).first()

    if not session:
        return jsonify(
            success=True,
            message="No interrupted session",
            locked=False
        )

    now = datetime.now(timezone.utc)

    session.status = "IMPROPER"
    session.shutdown_status = "IMPROPER"
    session.logout_time = now

    system.status = "LOCKED"
    system.current_student_id = None
    system.locked_reason = "Unexpected shutdown detected"
    system.locked_at = now

    db.session.add(
        SystemLock(
            system_id=system_id,
            reason="Unexpected shutdown detected",
            status="LOCKED"
        )
    )

    db.session.commit()

    return jsonify(
        success=True,
        message="Previous session closed and system locked",
        locked=True
    )