
from flask import Blueprint, request, jsonify

from services.application_service import ApplicationService
from exceptions.application_exceptions import (
    ApplicationNotFound,
    DuplicateApplication
)

application_bp = Blueprint(
    "applications",
    __name__,
    url_prefix="/applications"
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
def create_application():
    try:
        data = request.get_json()

        application = ApplicationService.create_application(data)

        return jsonify(application_to_dict(application)), 201

    except DuplicateApplication as e:
        return jsonify({"error": str(e)}), 409


# GET ALL
@application_bp.route("/", methods=["GET"])
def list_applications():
    user_id = request.args.get("user_id", type=int)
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
def get_application(application_id):
    try:
        application = ApplicationService.get_application(
            application_id
        )

        return jsonify(application_to_dict(application)), 200

    except ApplicationNotFound as e:
        return jsonify({"error": str(e)}), 404


# UPDATE
@application_bp.route("/<int:application_id>", methods=["PUT"])
def update_application(application_id):
    try:
        data = request.get_json()

        application = ApplicationService.update_application(
            application_id, data
        )

        return jsonify(application_to_dict(application)), 200

    except ApplicationNotFound as e:
        return jsonify({"error": str(e)}), 404

    except DuplicateApplication as e:
        return jsonify({"error": str(e)}), 409


# DELETE
@application_bp.route("/<int:application_id>", methods=["DELETE"])
def delete_application(application_id):
    try:
        ApplicationService.delete_application(application_id)

        return jsonify({
            "message": "Application deleted successfully"
        }), 200

    except ApplicationNotFound as e:
        return jsonify({"error": str(e)}), 404
