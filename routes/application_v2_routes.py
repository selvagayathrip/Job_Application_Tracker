from flask import request, jsonify
from flask_openapi3 import APIBlueprint
from pydantic import BaseModel
from flask_jwt_extended import jwt_required, get_jwt_identity

from api.services.application_service import ApplicationService
class ApplicationQuery(BaseModel):
    format: str = "default"

application_v2_bp = APIBlueprint(
    "applications_v2",
    __name__,
    url_prefix="/api/v2/applications",
    abp_security=[{"jwt": []}]
)
@application_v2_bp.get("/")
@jwt_required()
def v2_list_applications(query: ApplicationQuery):
    user_id = int(get_jwt_identity())

    applications, total, total_pages = (
        ApplicationService.list_applications(
            user_id=user_id,
            page=1,
            per_page=100
        )
    )

    if query.format == "summary":
        return jsonify({
            "total": total,
            "by_status": ApplicationService.get_application_stats(user_id)
        }), 200

    return jsonify({
        "data": [
            {
                "id": application.id,
                "company": application.company,
                "role": application.role,
                "status": application.status.value
            }
            for application in applications
        ],
        "total": total,
        "total_pages": total_pages
    }), 200