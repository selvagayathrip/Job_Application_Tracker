
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from marshmallow import ValidationError

from services.application_service import ApplicationService
from exceptions.application_exceptions import (
    ApplicationNotFound,
    DuplicateApplication
)
from schemas.application_schema import ApplicationSchema
from utils.error_handler import error_response


application_bp = Blueprint(
    "applications",
    __name__,
    url_prefix="/api/applications"
)


def application_to_dict(application):
    return {
        "id": application.id,
        "company": application.company,
        "role": application.role,
        "status": application.status.value,
        "applied_date": (
            application.applied_date.isoformat()
            if application.applied_date else None
        ),
        "notes": application.notes,
        "user_id": application.user_id
    }


# CREATE
@application_bp.route("/", methods=["POST"])
@jwt_required()
def create_application():
    user_id = int(get_jwt_identity())

    try:
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return error_response(
                "Bad Request",
                "Request body must be a valid JSON object",
                400
            )

        schema = ApplicationSchema()
        data = schema.load(data)
        data["user_id"] = user_id

        application = ApplicationService.create_application(data)

        return jsonify(application_to_dict(application)), 201

    except ValidationError as e:
        return error_response(
            "Validation Failed", e.messages, 400
        )

    except DuplicateApplication as e:
        return error_response(
            "Duplicate Application", str(e), 409
        )


# GET ALL
@application_bp.route("/", methods=["GET"])
@jwt_required()
def list_applications():
    user_id = int(get_jwt_identity())
    status = request.args.get("status")

    applications = ApplicationService.list_applications(
        user_id=user_id,
        status=status
    )

    return jsonify([
        application_to_dict(app) for app in applications
    ]), 200


# GET BY ID
@application_bp.route("/<int:application_id>", methods=["GET"])
@jwt_required()
def get_application(application_id):
    try:
        user_id = int(get_jwt_identity())

        application = ApplicationService.get_application(
            application_id, user_id
        )

        return jsonify(application_to_dict(application)), 200

    except ApplicationNotFound as e:
        return error_response(
            "Not Found", str(e), 404
        )


# UPDATE
@application_bp.route("/<int:application_id>", methods=["PUT"])
@jwt_required()
def update_application(application_id):
    try:
        user_id = int(get_jwt_identity())

        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return error_response(
                "Bad Request",
                "Request body must be a valid JSON object",
                400
            )

        schema = ApplicationSchema()
        data = schema.load(data, partial=True)

        application = ApplicationService.update_application(
            application_id, data, user_id
        )

        return jsonify(application_to_dict(application)), 200

    except ValidationError as e:
        return error_response(
            "Validation Failed", e.messages, 400
        )

    except ApplicationNotFound as e:
        return error_response(
            "Not Found", str(e), 404
        )

    except DuplicateApplication as e:
        return error_response(
            "Duplicate Application", str(e), 409
        )


# DELETE
@application_bp.route("/<int:application_id>", methods=["DELETE"])
@jwt_required()
def delete_application(application_id):
    try:
        user_id = int(get_jwt_identity())

        ApplicationService.delete_application(
            application_id, user_id
        )

        return jsonify({
            "message": "Application deleted successfully"
        }), 200

    except ApplicationNotFound as e:
        return error_response(
            "Not Found", str(e), 404
        )
