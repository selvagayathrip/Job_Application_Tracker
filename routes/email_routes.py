from flask_openapi3 import APIBlueprint
from flask import jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from models.job import User
from api.services.application_service import ApplicationService
from api.services.email_service import send_weekly_digest


email_bp = APIBlueprint(
    "emails",
    __name__,
    url_prefix="/api/email",
    abp_security=[{"jwt": []}]
)


@email_bp.post(
    "/weekly-digest",
    summary="Send Weekly Application Digest"
)
@jwt_required()
def weekly_digest():

    user_id = int(get_jwt_identity())

    user = User.query.get(user_id)

    if not user:
        return jsonify({
            "error": "User not found"
        }), 404

    applications = (
        ApplicationService.get_recently_updated_applications(user_id)
    )

    success = send_weekly_digest(user, applications)

    if success:
        return jsonify({
            "message": "Weekly digest sent successfully",
            "applications_count": len(applications)
        }), 200

    return jsonify({
        "error": "Failed to send weekly digest"
    }), 500