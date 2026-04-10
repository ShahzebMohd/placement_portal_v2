import os
import uuid
from flask import Blueprint, request, jsonify, current_app, make_response
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.utils import secure_filename
from celery.result import AsyncResult

from extensions import db, cache
from models.user import User
from models.student_profile import StudentProfile
from models.drive import Drive
from models.application import Application
from tasks import export_student_applications_csv

student_bp = Blueprint("student", __name__, url_prefix="/api/student")

ALLOWED_EXTENSIONS = {"pdf", "doc", "docx"}


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def student_drives_cache_key(user_id: int) -> str:
    return f"student_drives_{user_id}"


@student_bp.route("/profile", methods=["GET"])
@jwt_required()
def get_student_profile():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)

    if not user or user.role != "student":
        return jsonify({"message": "Unauthorized"}), 403

    profile = StudentProfile.query.filter_by(user_id=user_id).first()

    return jsonify({
        "user": user.to_dict(),
        "profile": profile.to_dict() if profile else None
    }), 200


@student_bp.route("/profile", methods=["POST"])
@jwt_required()
def save_student_profile():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)

    if not user or user.role != "student":
        return jsonify({"message": "Unauthorized"}), 403

    data = request.get_json() or {}

    profile = StudentProfile.query.filter_by(user_id=user_id).first()
    if not profile:
        profile = StudentProfile(user_id=user_id)

    profile.branch = data.get("branch")
    profile.cgpa = data.get("cgpa")
    profile.passing_year = data.get("passing_year")
    profile.phone = data.get("phone")
    profile.skills = data.get("skills")

    db.session.add(profile)
    db.session.commit()

    cache.delete(student_drives_cache_key(user_id))

    return jsonify({"message": "Student profile saved", "profile": profile.to_dict()}), 200


@student_bp.route("/upload-resume", methods=["POST"])
@jwt_required()
def upload_resume():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)

    if not user or user.role != "student":
        return jsonify({"message": "Unauthorized"}), 403

    if "resume" not in request.files:
        return jsonify({"message": "No file provided"}), 400

    file = request.files["resume"]

    if file.filename == "":
        return jsonify({"message": "No file selected"}), 400

    if not allowed_file(file.filename):
        return jsonify({"message": "Only PDF, DOC, DOCX files are allowed"}), 400

    upload_folder = current_app.config["UPLOAD_FOLDER"]
    os.makedirs(upload_folder, exist_ok=True)

    safe_name = secure_filename(file.filename)
    ext = safe_name.rsplit(".", 1)[1].lower()
    unique_name = f"{uuid.uuid4().hex}.{ext}"
    save_path = os.path.join(upload_folder, unique_name)

    file.save(save_path)

    profile = StudentProfile.query.filter_by(user_id=user_id).first()
    if not profile:
        profile = StudentProfile(user_id=user_id)

    profile.resume_path = save_path
    db.session.add(profile)
    db.session.commit()

    return jsonify({
        "message": "Resume uploaded successfully",
        "resume_path": save_path
    }), 200
    
from flask import current_app, send_file
import os

@student_bp.route("/resume", methods=["GET"])
@jwt_required()
def get_resume():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)

    if not user or user.role != "student":
        return jsonify({"message": "Unauthorized"}), 403

    profile = StudentProfile.query.filter_by(user_id=user_id).first()
    if not profile or not profile.resume_path:
        return jsonify({"message": "Resume not found"}), 404

    if not os.path.exists(profile.resume_path):
        return jsonify({"message": "Resume file missing on server"}), 404

    return send_file(profile.resume_path, as_attachment=False)


@student_bp.route("/drives", methods=["GET"])
@jwt_required()
def get_approved_drives():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)

    if not user or user.role != "student":
        return jsonify({"message": "Unauthorized"}), 403

    profile = StudentProfile.query.filter_by(user_id=user_id).first()
    if not profile:
        return jsonify({"message": "Complete student profile first"}), 400

    cache_key = student_drives_cache_key(user_id)
    cached = cache.get(cache_key)
    if cached is not None:
        return jsonify({"drives": cached}), 200

    drives = Drive.query.filter_by(status="approved").order_by(Drive.id.desc()).all()

    eligible_drives = []
    for drive in drives:
        branch_ok = True
        cgpa_ok = True
        year_ok = True

        if drive.branch_criteria and profile.branch:
            branch_ok = profile.branch.lower() in drive.branch_criteria.lower()

        if drive.min_cgpa is not None and profile.cgpa is not None:
            cgpa_ok = profile.cgpa >= drive.min_cgpa

        if drive.passing_year is not None and profile.passing_year is not None:
            year_ok = profile.passing_year == drive.passing_year

        if branch_ok and cgpa_ok and year_ok:
            eligible_drives.append(drive.to_dict())

    cache.set(cache_key, eligible_drives, timeout=60)

    return jsonify({"drives": eligible_drives}), 200


@student_bp.route("/apply/<int:drive_id>", methods=["POST"])
@jwt_required()
def apply_to_drive(drive_id):
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)

    if not user or user.role != "student":
        return jsonify({"message": "Unauthorized"}), 403

    profile = StudentProfile.query.filter_by(user_id=user_id).first()
    if not profile:
        return jsonify({"message": "Complete student profile first"}), 400

    drive = Drive.query.get(drive_id)
    if not drive or drive.status != "approved":
        return jsonify({"message": "Drive not found or not approved"}), 404

    existing_application = Application.query.filter_by(
        student_user_id=user_id,
        drive_id=drive_id
    ).first()

    if existing_application:
        return jsonify({"message": "You have already applied to this drive"}), 409

    branch_ok = True
    cgpa_ok = True
    year_ok = True

    if drive.branch_criteria and profile.branch:
        branch_ok = profile.branch.lower() in drive.branch_criteria.lower()

    if drive.min_cgpa is not None and profile.cgpa is not None:
        cgpa_ok = profile.cgpa >= drive.min_cgpa

    if drive.passing_year is not None and profile.passing_year is not None:
        year_ok = profile.passing_year == drive.passing_year

    if not (branch_ok and cgpa_ok and year_ok):
        return jsonify({"message": "You are not eligible for this drive"}), 403

    application = Application(
        student_user_id=user_id,
        drive_id=drive_id,
        status="applied"
    )

    db.session.add(application)
    db.session.commit()

    cache.delete(student_drives_cache_key(user_id))

    return jsonify({"message": "Applied successfully", "application": application.to_dict()}), 201


@student_bp.route("/applications", methods=["GET"])
@jwt_required()
def my_applications():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)

    if not user or user.role != "student":
        return jsonify({"message": "Unauthorized"}), 403

    applications = Application.query.filter_by(student_user_id=user_id).order_by(Application.id.desc()).all()

    result = []
    for app_item in applications:
        result.append({
            "id": app_item.id,
            "status": app_item.status,
            "application_date": app_item.application_date.isoformat() if app_item.application_date else None,
            "remarks": app_item.remarks,
            "drive": app_item.drive.to_dict() if app_item.drive else None
        })

    return jsonify({"applications": result}), 200


@student_bp.route("/applications/export", methods=["POST"])
@jwt_required()
def start_export_my_applications_csv():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)

    if not user or user.role != "student":
        return jsonify({"message": "Unauthorized"}), 403

    task = export_student_applications_csv.delay(user_id)
    return jsonify({"task_id": task.id}), 202


@student_bp.route("/applications/export-status/<task_id>", methods=["GET"])
@jwt_required()
def export_status(task_id):
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)

    if not user or user.role != "student":
        return jsonify({"message": "Unauthorized"}), 403

    result = AsyncResult(task_id)

    if result.state == "PENDING":
        return jsonify({"state": "PENDING"}), 200
    elif result.state == "SUCCESS":
        filename = result.result
        return jsonify({"state": "SUCCESS", "filename": filename}), 200
    elif result.state == "FAILURE":
        return jsonify({"state": "FAILURE"}), 200
    else:
        return jsonify({"state": result.state}), 200


@student_bp.route("/applications/export-download/<filename>", methods=["GET"])
@jwt_required()
def download_exported_applications(filename):
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)

    if not user or user.role != "student":
        return jsonify({"message": "Unauthorized"}), 403

    export_dir = os.path.join(os.getcwd(), "exports")
    filepath = os.path.join(export_dir, filename)

    if not os.path.exists(filepath):
        return jsonify({"message": "File not found"}), 404

    with open(filepath, "r", encoding="utf-8") as f:
        csv_content = f.read()

    response = make_response(csv_content)
    response.headers["Content-Disposition"] = f"attachment; filename={filename}"
    response.headers["Content-Type"] = "text/csv; charset=utf-8"

    return response
