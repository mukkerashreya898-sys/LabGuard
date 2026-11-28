from flask import Blueprint, request, jsonify

from database import db
from models import Student


students_bp = Blueprint(
    "students",
    __name__,
    url_prefix="/api/students"
)


@students_bp.route("", methods=["GET"])
def get_students():

    students = Student.query.order_by(
        Student.student_id
    ).all()

    return jsonify({
        "success": True,
        "students": [
            {
                "student_id": student.student_id,
                "name": student.name,
                "username": student.username,
                "assigned_system_id": student.assigned_system_id
            }
            for student in students
        ]
    })


@students_bp.route("", methods=["POST"])
def create_student():

    data = request.get_json() or {}

    required = [
        "name",
        "username",
        "password",
        "assigned_system_id"
    ]

    missing = [
        field for field in required
        if not data.get(field)
    ]

    if missing:
        return jsonify({
            "success": False,
            "message": "Missing fields",
            "fields": missing
        }), 400

    if Student.query.filter_by(
        username=data["username"]
    ).first():

        return jsonify({
            "success": False,
            "message": "Username already exists"
        }), 409

    student = Student(
        name=data["name"],
        username=data["username"],
        assigned_system_id=data["assigned_system_id"]
    )

    student.set_password(data["password"])

    db.session.add(student)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": "Student created",
        "student_id": student.student_id
    }), 201