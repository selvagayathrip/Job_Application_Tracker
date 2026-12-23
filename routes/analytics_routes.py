
from flask_openapi3 import APIBlueprint
from flask import jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from api.services.analytics_service import AnalyticsService

analytics_bp = APIBlueprint(
    "analytics",
    __name__,
    url_prefix="/api/analytics",
    abp_security=[{"jwt": []}]
)


@analytics_bp.get("")
@jwt_required()
def get_analytics():

    user_id = int(get_jwt_identity())

    analytics = AnalyticsService.get_all_analytics(user_id)

    return jsonify({
        "message": "Analytics fetched successfully",
        "data": analytics
    }), 200
