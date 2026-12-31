from flask import jsonify
from flask_openapi3 import APIBlueprint
from flask_jwt_extended import jwt_required

from routes.application_routes import application_to_dict
from api.services.application_service import ApplicationService


application_v1_bp = APIBlueprint(
    "applications_v1",
    __name__,
    url_prefix="/api/v1/applications",
    abp_security=[{"jwt": []}]
)


@application_v1_bp.get("/")
@jwt_required()
def v1_list_applications():
    from flask_jwt_extended import get_jwt_identity

    user_id = int(get_jwt_identity())

    applications, total, total_pages = (
        ApplicationService.list_applications(
            user_id=user_id,
            page=1,
            per_page=10
        )
    )

    response = jsonify([
        application_to_dict(application)
        for application in applications
    ])

    response.headers["Deprecation"] = "true"
    response.headers["X-Total-Count"] = str(total)

    return response, 200