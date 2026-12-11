from PyPDF2 import PdfReader
import os

from flask import (
    Blueprint,
    request,
    jsonify,
    current_app,
    send_from_directory
)

from werkzeug.utils import secure_filename
from models.job import JobApplication
from extensions import db

resume_bp = Blueprint("resume", __name__)

ALLOWED_EXTENSIONS = {"pdf"}


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


# UPLOAD RESUME
@resume_bp.route("/upload-resume/<int:application_id>", methods=["POST"])
def upload_resume(application_id):

    application = db.session.get(JobApplication, application_id)

    if not application:
        return jsonify({"error": "Application not found"}), 404

    if "resume" not in request.files:
        return jsonify({"error": "No resume file provided"}), 400

    file = request.files["resume"]

    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    if not allowed_file(file.filename):
        return jsonify({"error": "Only PDF files are allowed"}), 400

    filename = secure_filename(file.filename)

    # Create unique filename
    filename = f"application_{application_id}_{filename}"

    upload_folder = current_app.config["UPLOAD_FOLDER"]
    os.makedirs(upload_folder, exist_ok=True)

    file_path = os.path.join(upload_folder, filename)

    file.save(file_path)

    # Store resume path in database
    application.resume_path = filename

    db.session.commit()

    return jsonify({
        "message": "Resume uploaded successfully",
        "application_id": application_id,
        "resume_path": filename
    }), 201


# VIEW RESUME
@resume_bp.route("/files/<filename>", methods=["GET"])
def get_resume(filename):

    upload_folder = current_app.config["UPLOAD_FOLDER"]

    return send_from_directory(
        upload_folder,
        filename,
        as_attachment=False
    )

# EXTRACT RESUME TEXT
@resume_bp.route("/extract-resume/<int:application_id>", methods=["GET"])
def extract_resume(application_id):

    application = db.session.get(JobApplication, application_id)

    if not application or not application.resume_path:
        return jsonify({"error": "Resume not found"}), 404

    file_path = os.path.join(
        current_app.config["UPLOAD_FOLDER"],
        application.resume_path
    )

    reader = PdfReader(file_path)

    text = ""

    for page in reader.pages:
        text += page.extract_text() or ""

    # Identify skills from resume
    skills_list = [
        "Python",
        "Java",
        "Flask",
        "Django",
        "SQL",
        "PostgreSQL",
        "HTML",
        "CSS",
        "JavaScript",
        "React"
    ]

    extracted_skills = []

    for skill in skills_list:
        if skill.lower() in text.lower():
            extracted_skills.append(skill)

    return jsonify({
        "application_id": application_id,
        "resume_text": text,
        "extracted_skills": extracted_skills
    }), 200