from datetime import datetime
from flask_openapi3 import APIBlueprint
from pydantic import BaseModel, Field
from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from marshmallow import ValidationError

from services.application_service import ApplicationService
from exceptions.application_exceptions import (
    ApplicationNotFound,
    DuplicateApplication
)
from schemas.application_schema import ApplicationSchema
from utils.error_handler import error_response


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

