from flask import Flask, jsonify
from flask_cors import CORS

from config import Config
from database import db
from models import Admin, Student, System

from routes.auth import auth_bp
from routes.sessions import sessions_bp
from routes.students import students_bp
from routes.systems import systems_bp
from routes.agent import agent_bp

def create_app():
    app = Flask(__name__)

    app.config.from_object(Config)

    CORS(app)

    db.init_app(app)

    # Register all API routes
    app.register_blueprint(auth_bp)
    app.register_blueprint(sessions_bp)
    app.register_blueprint(students_bp)
    app.register_blueprint(systems_bp)
    app.register_blueprint(agent_bp)

    @app.get('/api/health')
    def health():
        return jsonify(
            success=True,
            application='LabGuard',
            status='running'
        )

    with app.app_context():
        db.create_all()
        seed_database()

    return app


def seed_database():

    if not Admin.query.filter_by(username='admin').first():
        admin = Admin(username='admin')
        admin.set_password('admin123')
        db.session.add(admin)

    if System.query.count() == 0:
        db.session.add_all([
            System(
                system_name=f'System {i}',
                status='FREE'
            )
            for i in range(1, 5)
        ])
        db.session.flush()

    samples = [
        ('Mukkera Shreya', 'shreya', 1),
        ('Student Two', 'student2', 2),
        ('Student Three', 'student3', 3),
        ('Student Four', 'student4', 4)
    ]

    for name, username, system_id in samples:

        if not Student.query.filter_by(username=username).first():

            student = Student(
                name=name,
                username=username,
                assigned_system_id=system_id
            )

            student.set_password('student123')
            db.session.add(student)

    db.session.commit()


app = create_app()


if __name__ == '__main__':
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=False
    )