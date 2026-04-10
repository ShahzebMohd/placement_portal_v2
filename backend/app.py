import csv
import io
from extensions import db, migrate, jwt, bcrypt, cors, cache
from flask import make_response
from flask import Flask, jsonify
from config import Config
from extensions import db, migrate, jwt, bcrypt, cors
from celery_utils import celery_init_app

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    bcrypt.init_app(app)
    cors.init_app(app)
    cache.init_app(app)
    celery_init_app(app)

    from models import User, StudentProfile, CompanyProfile
    from routes.auth import auth_bp
    from routes.student import student_bp
    from routes.company import company_bp
    from routes.admin import admin_bp

    app.register_blueprint(admin_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(company_bp)

    @app.route("/")
    def home():
        return jsonify({"message": "Placement Portal API running"})

    @app.route("/api/health")
    def health():
        return jsonify({"status": "ok"})

    with app.app_context():
        db.create_all()

    return app

app = create_app()

if __name__ == "__main__":
    app.run(port=5001, debug=True)
