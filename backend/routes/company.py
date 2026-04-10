import os
from flask import Blueprint, request, jsonify, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity

from extensions import db, cache
from models.user import User
from models.company_profile import CompanyProfile
from models.student_profile import StudentProfile
from models.drive import Drive
from models.application import Application

company_bp = Blueprint("company", __name__, url_prefix="/api/company")


@company_bp.route("/profile", methods=["GET"])
@jwt_required()
def get_company_profile():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)

    if not user or user.role != "company":
        return jsonify({"message": "Unauthorized"}), 403

    profile = CompanyProfile.query.filter_by(user_id=user_id).first()

    return jsonify({
        "user": user.to_dict(),
        "profile": profile.to_dict() if profile else None
    }), 200


@company_bp.route("/profile", methods=["POST"])
@jwt_required()
def save_company_profile():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)

    if not user or user.role != "company":
        return jsonify({"message": "Unauthorized"}), 403

    data = request.get_json()

    profile = CompanyProfile.query.filter_by(user_id=user_id).first()
    if not profile:
        profile = CompanyProfile(
            user_id=user_id,
            company_name=data.get("company_name", "")
        )

    profile.company_name = data.get("company_name")
    profile.hr_name = data.get("hr_name")
    profile.website = data.get("website")
    profile.description = data.get("description")

    db.session.add(profile)
    db.session.commit()

    return jsonify({
        "message": "Company profile saved",
        "profile": profile.to_dict()
    }), 200


@company_bp.route("/drives", methods=["POST"])
@jwt_required()
def create_drive():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)

    if not user or user.role != "company":
        return jsonify({"message": "Unauthorized"}), 403

    profile = CompanyProfile.query.filter_by(user_id=user_id).first()
    if not profile:
        return jsonify({"message": "Complete company profile first"}), 400

    if profile.approval_status != "approved":
        return jsonify({"message": "Company is not approved by admin"}), 403

    data = request.get_json()

    drive = Drive(
        company_user_id=user_id,
        job_title=data.get("job_title"),
        job_description=data.get("job_description"),
        branch_criteria=data.get("branch_criteria"),
        min_cgpa=data.get("min_cgpa"),
        passing_year=data.get("passing_year"),
        application_deadline=data.get("application_deadline"),
        salary=data.get("salary"),
        location=data.get("location"),
        status="pending"
    )

    db.session.add(drive)
    db.session.commit()

    cache.delete("admin_dashboard_stats")

    return jsonify({
        "message": "Drive created successfully",
        "drive": drive.to_dict()
    }), 201


@company_bp.route("/drives", methods=["GET"])
@jwt_required()
def list_company_drives():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)

    if not user or user.role != "company":
        return jsonify({"message": "Unauthorized"}), 403

    drives = Drive.query.filter_by(company_user_id=user_id).order_by(Drive.id.desc()).all()

    return jsonify({"drives": [drive.to_dict() for drive in drives]}), 200


@company_bp.route("/applications", methods=["GET"])
@jwt_required()
def list_company_applications():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)

    if not user or user.role != "company":
        return jsonify({"message": "Unauthorized"}), 403

    company_drives = Drive.query.filter_by(company_user_id=user_id).all()
    drive_ids = [drive.id for drive in company_drives]

    if not drive_ids:
        return jsonify({"applications": []}), 200

    applications = Application.query.filter(
        Application.drive_id.in_(drive_ids)
    ).order_by(Application.id.desc()).all()

    result = []
    for application in applications:
        student_profile = None
        if application.student:
            student_profile = StudentProfile.query.filter_by(user_id=application.student.id).first()

        result.append({
            "id": application.id,
            "status": application.status,
            "remarks": application.remarks,
            "application_date": application.application_date.isoformat() if application.application_date else None,
            "student": application.student.to_dict() if application.student else None,
            "student_profile": student_profile.to_dict() if student_profile else None,
            "drive": application.drive.to_dict() if application.drive else None
        })

    return jsonify({"applications": result}), 200


@company_bp.route("/applications/<int:application_id>/status", methods=["POST"])
@jwt_required()
def update_application_status(application_id):
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)

    if not user or user.role != "company":
        return jsonify({"message": "Unauthorized"}), 403

    application = Application.query.get(application_id)
    if not application:
        return jsonify({"message": "Application not found"}), 404

    if not application.drive or application.drive.company_user_id != user_id:
        return jsonify({"message": "You can only manage applications for your own drives"}), 403

    data = request.get_json()
    new_status = data.get("status")
    remarks = data.get("remarks")

    allowed_statuses = ["applied", "shortlisted", "selected", "rejected"]
    if new_status not in allowed_statuses:
        return jsonify({"message": "Invalid status"}), 400

    application.status = new_status
    application.remarks = remarks

    db.session.commit()

    cache.delete("admin_dashboard_stats")

    return jsonify({
        "message": "Application status updated",
        "application": application.to_dict()
    }), 200


@company_bp.route("/students/<int:student_id>/resume", methods=["GET"])
@jwt_required()
def company_view_student_resume(student_id):
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)

    if not user or user.role != "company":
        return jsonify({"message": "Unauthorized"}), 403

    student = StudentProfile.query.filter_by(user_id=student_id).first()

    if not student:
        return jsonify({"message": "Student not found"}), 404

    if not student.resume_path:
        return jsonify({"message": "Resume not found"}), 404

    if not os.path.exists(student.resume_path):
        return jsonify({"message": "Resume file missing on server"}), 404

    return send_file(student.resume_path, as_attachment=False)
