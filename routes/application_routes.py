from datetime import datetime
from pydantic import BaseModel, Field
from flask_openapi3 import APIBlueprint, FileStorage
from flask import request, jsonify, send_file
import io
import csv
from flask_jwt_extended import jwt_required, get_jwt_identity
from marshmallow import ValidationError
from api.services.application_service import ApplicationService
from exceptions.application_exceptions import (
    ApplicationNotFound,
    DuplicateApplication
)
from schemas.application_schema import ApplicationSchema
from utils.error_handler import error_response
class UploadCSVForm(BaseModel):
    file: FileStorage = Field(...)


# CREATE REQUEST BODY
class CreateApplicationBody(BaseModel):
    company: str = Field(..., min_length=1)
    role: str = Field(..., min_length=1)
    status: str = "APPLIED"
    notes: str | None = None
    interview_at: datetime | None = None



# UPDATE REQUEST BODY
class UpdateApplicationBody(BaseModel):
    company: str | None = None
    role: str | None = None
    status: str | None = None
    notes: str | None = None
    interview_at: datetime | None = None


# PATH PARAMETER MODEL
class ApplicationPath(BaseModel):
    application_id: int = Field(..., description="Application ID")


application_bp = APIBlueprint(
    "applications",
    __name__,
    url_prefix="/api/applications",
    abp_security=[{"jwt": []}]
)


def application_to_dict(application):
    return {
        "id": application.id,
        "company": application.company,
        "role": application.role,
        "status": application.status.value,
        "applied_date": application.applied_date.isoformat(),
        "notes": application.notes,
        "interview_at": (
            application.interview_at.isoformat()
            if application.interview_at else None
            ),
            "user_id": application.user_id
            }
# CREATE APPLICATION
@application_bp.post(
    "/",
    summary="Create Application",
    description="Create a new job application."
)
@jwt_required()
def create_application(body: CreateApplicationBody):
    user_id = int(get_jwt_identity())

    try:
        data = body.model_dump(exclude_unset=True)
        data["user_id"] = user_id

        schema = ApplicationSchema()
        data = schema.load(data)

        application = ApplicationService.create_application(data)

        return jsonify(application_to_dict(application)), 201

    except ValidationError as e:
        return error_response("Validation Failed", e.messages, 400)

    except DuplicateApplication as e:
        return error_response("Duplicate Application", str(e), 409)


# GET APPLICATION STATISTICS
@application_bp.get(
    "/stats",
    summary="Get Application Statistics",
    description="Get application counts grouped by status."
)
@jwt_required()
def application_stats():
    user_id = int(get_jwt_identity())

    stats = ApplicationService.get_application_stats(user_id)

    return jsonify(stats), 200

# EXPORT APPLICATIONS
@application_bp.get(
    "/export",
    summary="Export Applications as CSV"
)
@jwt_required()
def export_applications():
    user_id = int(get_jwt_identity())
    applications, total, total_pages = (
        ApplicationService.list_applications(
            user_id=user_id,
            page=1,
            per_page=100
        )
    )
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "id",
        "company",
        "role",
        "status",
        "applied_date",
        "notes",
        "interview_at"
    ])

    for application in applications:
        writer.writerow([
            application.id,
            application.company,
            application.role,
            application.status.value,
            application.applied_date.isoformat(),
            application.notes or "",
            application.interview_at.isoformat()
            if application.interview_at else ""
        ])

    output.seek(0)

    return send_file(
        io.BytesIO(output.getvalue().encode("utf-8-sig")),
        mimetype="text/csv",
        as_attachment=True,
        download_name="applications.csv"
    )


# GET ALL APPLICATIONS
@application_bp.get(
    "/",
    summary="Get All Applications",
    description="Get applications with pagination and optional status filtering."
)
@jwt_required()
def list_applications():
    user_id = int(get_jwt_identity())

    status = request.args.get("status")
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 10, type=int)

    if page < 1:
        return error_response(
            "Validation Failed",
            "Page must be at least 1",
            400
        )

    if per_page < 1 or per_page > 100:
        return error_response(
            "Validation Failed",
            "Per page must be between 1 and 100",
            400
        )

    try:
        applications, total, total_pages = (
            ApplicationService.list_applications(
                user_id=user_id,
                status=status,
                page=page,
                per_page=per_page
            )
        )

        response = jsonify([
            application_to_dict(application)
            for application in applications
        ])

        response.headers["X-Total-Count"] = str(total)
        response.headers["X-Total-Pages"] = str(total_pages)
        response.headers["X-Current-Page"] = str(page)

        return response, 200

    except ValueError as e:
        return error_response("Validation Failed", str(e), 400)


# GET APPLICATION BY ID
@application_bp.get(
    "/<int:application_id>",
    summary="Get Application By ID",
    description="Retrieve one application using its ID."
)
@jwt_required()
def get_application(path: ApplicationPath):
    application_id = path.application_id
    user_id = int(get_jwt_identity())

    try:
        application = ApplicationService.get_application(
            application_id,
            user_id
        )

        return jsonify(application_to_dict(application)), 200

    except ApplicationNotFound as e:
        return error_response("Not Found", str(e), 404)


# UPDATE APPLICATION
@application_bp.patch(
    "/<int:application_id>",
    summary="Update Application",
    description="Partially update an existing job application."
)
@jwt_required()
def update_application(
    path: ApplicationPath,
    body: UpdateApplicationBody
):
    application_id = path.application_id
    user_id = int(get_jwt_identity())

    try:
        data = body.model_dump(exclude_unset=True)

        schema = ApplicationSchema()
        data = schema.load(data, partial=True)

        application = ApplicationService.update_application(
            application_id,
            data,
            user_id
        )

        return jsonify(application_to_dict(application)), 200

    except ValidationError as e:
        return error_response("Validation Failed", e.messages, 400)

    except ApplicationNotFound as e:
        return error_response("Not Found", str(e), 404)

    except DuplicateApplication as e:
        return error_response("Duplicate Application", str(e), 409)


# DELETE APPLICATION
@application_bp.delete(
    "/<int:application_id>",
    summary="Delete Application",
    description="Delete an existing job application."
)
@jwt_required()
def delete_application(path: ApplicationPath):
    application_id = path.application_id
    user_id = int(get_jwt_identity())

    try:
        ApplicationService.delete_application(
            application_id,
            user_id
        )

        return jsonify({
            "message": "Application deleted successfully"
        }), 200

    except ApplicationNotFound as e:
        return error_response("Not Found", str(e), 404)

# STORE CSV IMPORT ERROR LOGS
IMPORT_ERROR_LOGS = {}


# IMPORT APPLICATIONS FROM CSV

@application_bp.post(
    "/import",
    summary="Import Applications from CSV"
)
@jwt_required()
def import_applications(form: UploadCSVForm):

    user_id = int(get_jwt_identity())
    file = form.file

    if not file:
        return jsonify({"error": "CSV file is required"}), 400

    if not file.filename.lower().endswith(".csv"):
        return jsonify({"error": "Only CSV files are allowed"}), 400

    try:
        csv_data = file.read().decode("utf-8-sig")
    except UnicodeDecodeError:
        return jsonify({"error": "Invalid CSV encoding"}), 400

    reader = csv.DictReader(io.StringIO(csv_data))

    required_headers = [
        "id",
        "company",
        "role",
        "status",
        "applied_date",
        "notes",
        "interview_at"
    ]

    if not reader.fieldnames or not all(
        header in reader.fieldnames
        for header in required_headers
    ):
        return jsonify({"error": "Invalid CSV headers"}), 400

    imported_count = 0
    updated_count = 0
    errors = []
    error_rows = []

    valid_statuses = [
        "APPLIED",
        "PHONE_SCREEN",
        "INTERVIEW",
        "OFFER",
        "REJECTED"
    ]

    for row_number, row in enumerate(reader, start=2):

        try:
            company = (row.get("company") or "").strip()
            role = (row.get("role") or "").strip()
            status = (row.get("status") or "").strip().upper()
            applied_date = (row.get("applied_date") or "").strip()
            notes = (row.get("notes") or "").strip()
            application_id = (row.get("id") or "").strip()
            interview_at = (row.get("interview_at") or "").strip()

            if not company or not role:
                raise ValueError("Company and role are required")

            if status not in valid_statuses:
                raise ValueError("Invalid application status")

            parsed_date = datetime.strptime(
                applied_date, "%Y-%m-%d"
            ).date()

            parsed_interview = (
                datetime.fromisoformat(interview_at)
                if interview_at else None
            )

            data = {
                "company": company,
                "role": role,
                "status": status,
                "applied_date": parsed_date,
                "notes": notes or None,
                "interview_at": parsed_interview
            }

            if application_id:

                application_id = int(application_id)

                ApplicationService.update_application(
                    application_id,
                    data,
                    user_id
                )

                updated_count += 1

            else:

                data["user_id"] = user_id

                ApplicationService.create_application(data)

                imported_count += 1

        except (
            ValueError,
            ValidationError,
            DuplicateApplication,
            ApplicationNotFound
        ) as e:

            errors.append({
                "row": row_number,
                "error": f"{type(e).__name__}: {str(e)}"
            })

            error_rows.append({
                "row": row_number,
                "company": row.get("company", ""),
                "role": row.get("role", ""),
                "error": str(e)
            })

        except Exception as e:

            errors.append({
                "row": row_number,
                "error": f"Import failed: {str(e)}"
            })

            error_rows.append({
                "row": row_number,
                "company": row.get("company", ""),
                "role": row.get("role", ""),
                "error": str(e)
            })

    IMPORT_ERROR_LOGS[user_id] = error_rows

    return jsonify({
        "message": "CSV import completed",
        "created_count": imported_count,
        "updated_count": updated_count,
        "failed_count": len(errors),
        "errors": errors,
        "error_rows": error_rows
    }), 200


# DOWNLOAD CSV IMPORT ERROR LOG

@application_bp.get(
    "/import/errors",
    summary="Download CSV Import Error Log"
)
@jwt_required()
def download_import_errors():

    user_id = int(get_jwt_identity())

    error_rows = IMPORT_ERROR_LOGS.get(user_id, [])

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "row",
        "company",
        "role",
        "error"
    ])

    writer.writerows([
        [
            item["row"],
            item["company"],
            item["role"],
            item["error"]
        ]
        for item in error_rows
    ])

    output.seek(0)

    return send_file(
        io.BytesIO(output.getvalue().encode("utf-8-sig")),
        mimetype="text/csv",
        as_attachment=True,
        download_name="import_errors.csv"
    )
