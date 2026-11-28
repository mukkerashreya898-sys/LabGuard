from datetime import datetime, timezone
from flask import Blueprint, jsonify, request
from database import db
from models import System, Student, LoginSession, SystemLock
systems_bp = Blueprint('systems', __name__, url_prefix='/api/systems')
def now(): return datetime.now(timezone.utc)
@systems_bp.get('')
def get_systems():
    result=[]
    for system in System.query.order_by(System.system_id).all():
        student=Student.query.get(system.current_student_id) if system.current_student_id else None
        result.append({'system_id':system.system_id,'system_name':system.system_name,'status':system.status,'student':({'student_id':student.student_id,'name':student.name,'username':student.username} if student else None),'locked_reason':system.locked_reason,'locked_at':system.locked_at.isoformat() if system.locked_at else None})
    return jsonify(success=True, systems=result)
@systems_bp.post('/<int:system_id>/lock')
def lock_system(system_id):
    system=System.query.get(system_id)
    if not system: return jsonify(success=False,message='System not found'),404
    data=request.get_json(silent=True) or {}
    reason=(data.get('reason') or 'Locked by administrator').strip()[:255]
    if system.status != 'LOCKED':
        session=LoginSession.query.filter_by(system_id=system_id,status='ACTIVE').first()
        if session:
            session.status='IMPROPER'; session.shutdown_status='IMPROPER'; session.logout_time=now()
        system.status='LOCKED'; system.locked_reason=reason; system.locked_at=now(); system.current_student_id=None
        db.session.add(SystemLock(system_id=system_id,reason=reason,status='LOCKED'))
        db.session.commit()
    return jsonify(success=True,message='System locked',system_id=system_id)
@systems_bp.post('/<int:system_id>/unlock')
def unlock_system(system_id):
    system=System.query.get(system_id)
    if not system: return jsonify(success=False,message='System not found'),404
    system.status='FREE'; system.locked_reason=None; system.locked_at=None; system.current_student_id=None
    lock=SystemLock.query.filter_by(system_id=system_id,status='LOCKED').order_by(SystemLock.locked_at.desc()).first()
    if lock: lock.status='UNLOCKED'; lock.unlocked_at=now(); lock.unlocked_by_admin=1
    db.session.commit()
    return jsonify(success=True,message='System unlocked',system_id=system_id)
