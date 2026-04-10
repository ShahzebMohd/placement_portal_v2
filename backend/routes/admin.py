import os
from celery.result import AsyncResult
from flask import Blueprint, jsonify, request, make_response
from flask_jwt_extended import jwt_required, get_jwt_identity
from flask import send_file
import os
from extensions import db, cache
from models.user import User
from models.company_profile import CompanyProfile
from models.student_profile import StudentProfile
from models.drive import Drive
from models.application import Application
from tasks import generate_monthly_report

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")


def is_admin(user_id: int) -> bool:
    user = User.query.get(user_id)
    return bool(user and user.role == "admin")


def get_dashboard_cache_key() -> str:
    return "admin_dashboard_stats"


@admin_bp.route("/dashboard", methods=["GET"])
@jwt_required()
def admin_dashboard():
    user_id = int(get_jwt_identity())

    if not is_admin(user_id):
        return jsonify({"message": "Unauthorized"}), 403

    cache_key = get_dashboard_cache_key()
    cached = cache.get(cache_key)
    if cached:
        return jsonify(cached), 200

    total_students = User.query.filter_by(role="student").count()
    total_companies = User.query.filter_by(role="company").count()
    total_drives = Drive.query.count()
    total_applications = Application.query.count()

    data = {
        "total_students": total_students,
        "total_companies": total_companies,
        "total_drives": total_drives,
        "total_applications": total_applications,
    }

    cache.set(cache_key, data, timeout=60)

    return jsonify(data), 200


@admin_bp.route("/companies", methods=["GET"])
@jwt_required()
def get_companies():
    user_id = int(get_jwt_identity())

    if not is_admin(user_id):
        return jsonify({"message": "Unauthorized"}), 403

    companies = CompanyProfile.query.all()

    result = []
    for company in companies:
        result.append(
            {
                **company.to_dict(),
                "user": company.user.to_dict() if company.user else None,
            }
        )

    return jsonify({"companies": result}), 200


@admin_bp.route("/students", methods=["GET"])
@jwt_required()
def get_students():
    user_id = int(get_jwt_identity())

    if not is_admin(user_id):
        return jsonify({"message": "Unauthorized"}), 403

    students = StudentProfile.query.all()

    result = []
    for student in students:
        result.append(
            {
                **student.to_dict(),
                "user": student.user.to_dict() if student.user else None,
            }
        )

    return jsonify({"students": result}), 200


@admin_bp.route("/drives", methods=["GET"])
@jwt_required()
def get_drives():
    user_id = int(get_jwt_identity())

    if not is_admin(user_id):
        return jsonify({"message": "Unauthorized"}), 403

    drives = Drive.query.order_by(Drive.id.desc()).all()

    result = []
    for drive in drives:
        result.append(
            {
                **drive.to_dict(),
                "company": drive.company.to_dict() if drive.company else None,
            }
        )

    return jsonify({"drives": result}), 200


@admin_bp.route("/applications", methods=["GET"])
@jwt_required()
def get_applications():
    user_id = int(get_jwt_identity())

    if not is_admin(user_id):
        return jsonify({"message": "Unauthorized"}), 403

    applications = Application.query.order_by(Application.id.desc()).all()

    result = []
    for application in applications:
        drive = application.drive
        company_profile = None
        student_profile = None

        if drive:
            company_profile = CompanyProfile.query.filter_by(user_id=drive.company_user_id).first()

        if application.student:
            student_profile = StudentProfile.query.filter_by(user_id=application.student.id).first()

        result.append({
            **application.to_dict(),
            "student": application.student.to_dict() if application.student else None,
            "student_profile": student_profile.to_dict() if student_profile else None,
            "drive": drive.to_dict() if drive else None,
            "company": company_profile.to_dict() if company_profile else None
        })

    return jsonify({"applications": result}), 200


@admin_bp.route("/companies/<int:profile_id>/approve", methods=["POST"])
@jwt_required()
def approve_company(profile_id):
    user_id = int(get_jwt_identity())

    if not is_admin(user_id):
        return jsonify({"message": "Unauthorized"}), 403

    company = CompanyProfile.query.get(profile_id)
    if not company:
        return jsonify({"message": "Company not found"}), 404

    company.approval_status = "approved"
    db.session.commit()

    cache.delete(get_dashboard_cache_key())

    return jsonify({"message": "Company approved"}), 200


@admin_bp.route("/companies/<int:profile_id>/reject", methods=["POST"])
@jwt_required()
def reject_company(profile_id):
    user_id = int(get_jwt_identity())

    if not is_admin(user_id):
        return jsonify({"message": "Unauthorized"}), 403

    company = CompanyProfile.query.get(profile_id)
    if not company:
        return jsonify({"message": "Company not found"}), 404

    company.approval_status = "rejected"
    db.session.commit()

    cache.delete(get_dashboard_cache_key())

    return jsonify({"message": "Company rejected"}), 200


@admin_bp.route("/drives/<int:drive_id>/approve", methods=["POST"])
@jwt_required()
def approve_drive(drive_id):
    user_id = int(get_jwt_identity())

    if not is_admin(user_id):
        return jsonify({"message": "Unauthorized"}), 403

    drive = Drive.query.get(drive_id)
    if not drive:
        return jsonify({"message": "Drive not found"}), 404

    drive.status = "approved"
    db.session.commit()

    cache.delete(get_dashboard_cache_key())

    return jsonify({"message": "Drive approved"}), 200


@admin_bp.route("/drives/<int:drive_id>/reject", methods=["POST"])
@jwt_required()
def reject_drive(drive_id):
    user_id = int(get_jwt_identity())

    if not is_admin(user_id):
        return jsonify({"message": "Unauthorized"}), 403

    drive = Drive.query.get(drive_id)
    if not drive:
        return jsonify({"message": "Drive not found"}), 404

    drive.status = "rejected"
    db.session.commit()

    cache.delete(get_dashboard_cache_key())

    return jsonify({"message": "Drive rejected"}), 200


@admin_bp.route("/users/<int:user_id>/toggle-blacklist", methods=["POST"])
@jwt_required()
def toggle_blacklist(user_id):
    admin_id = int(get_jwt_identity())

    if not is_admin(admin_id):
        return jsonify({"message": "Unauthorized"}), 403

    user = User.query.get(user_id)
    if not user:
        return jsonify({"message": "User not found"}), 404

    user.is_blacklisted = not user.is_blacklisted
    db.session.commit()

    cache.delete(get_dashboard_cache_key())

    return jsonify(
        {
            "message": "Blacklist status updated",
            "is_blacklisted": user.is_blacklisted,
        }
    ), 200


@admin_bp.route("/companies/<int:company_id>/blacklist", methods=["POST"])
@jwt_required()
def blacklist_company(company_id):
    current_user_id = int(get_jwt_identity())
    user = User.query.get(current_user_id)

    if not user or user.role != "admin":
        return jsonify({"message": "Unauthorized"}), 403

    company = CompanyProfile.query.get(company_id)
    if not company:
        return jsonify({"message": "Company not found"}), 404

    company_user = User.query.get(company.user_id)
    if not company_user:
        return jsonify({"message": "Company user not found"}), 404

    company_user.is_blacklisted = not company_user.is_blacklisted
    company_user.is_active = not company_user.is_blacklisted
    db.session.commit()

    cache.delete(get_dashboard_cache_key())

    return jsonify({
        "message": "Company blacklist status updated",
        "is_blacklisted": company_user.is_blacklisted
    }), 200
@admin_bp.route("/search", methods=["GET"])
@jwt_required()
def admin_search():
    user_id = int(get_jwt_identity())

    if not is_admin(user_id):
        return jsonify({"message": "Unauthorized"}), 403

    q = request.args.get("q", "").strip()
    if not q:
        return jsonify({"results": []}), 200

    like_pattern = f"%{q}%"

    matching_users = User.query.filter(
        (User.full_name.ilike(like_pattern)) | (User.email.ilike(like_pattern))
    ).all()

    result = [user.to_dict() for user in matching_users]

    return jsonify({"results": result}), 200


@admin_bp.route("/reports/generate", methods=["POST"])
@jwt_required()
def start_monthly_report():
    user_id = int(get_jwt_identity())

    if not is_admin(user_id):
        return jsonify({"message": "Unauthorized"}), 403

    task = generate_monthly_report.delay()
    return jsonify({"task_id": task.id}), 202


@admin_bp.route("/reports/status/<task_id>", methods=["GET"])
@jwt_required()
def monthly_report_status(task_id):
    user_id = int(get_jwt_identity())

    if not is_admin(user_id):
        return jsonify({"message": "Unauthorized"}), 403

    result = AsyncResult(task_id)

    if result.state == "PENDING":
        return jsonify({"state": "PENDING"}), 200
    elif result.state == "SUCCESS":
        return jsonify({"state": "SUCCESS", "filename": result.result}), 200
    elif result.state == "FAILURE":
        return jsonify({"state": "FAILURE"}), 200
    else:
        return jsonify({"state": result.state}), 200


@admin_bp.route("/reports/download/<filename>", methods=["GET"])
@jwt_required()
def download_monthly_report(filename):
    user_id = int(get_jwt_identity())

    if not is_admin(user_id):
        return jsonify({"message": "Unauthorized"}), 403

    report_dir = os.path.join(os.getcwd(), "reports")
    filepath = os.path.join(report_dir, filename)

    if not os.path.exists(filepath):
        return jsonify({"message": "Report not found"}), 404

    with open(filepath, "r", encoding="utf-8") as f:
        html_content = f.read()

    response = make_response(html_content)
    response.headers["Content-Type"] = "text/html; charset=utf-8"
    response.headers["Content-Disposition"] = f"attachment; filename={filename}"
    return response

@admin_bp.route("/students/<int:student_id>/resume", methods=["GET"])
@jwt_required()
def view_student_resume(student_id):
    admin_id = int(get_jwt_identity())

    if not is_admin(admin_id):
        return jsonify({"message": "Unauthorized"}), 403

    student = StudentProfile.query.get(student_id)

    if not student:
        student = StudentProfile.query.filter_by(user_id=student_id).first()

    if not student:
        return jsonify({"message": "Student not found"}), 404

    if not student.resume_path:
        return jsonify({"message": "Resume not found"}), 404

    if not os.path.exists(student.resume_path):
        return jsonify({"message": "Resume file missing on server"}), 404

    return send_file(student.resume_path, as_attachment=False)
