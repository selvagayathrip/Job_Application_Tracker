from functools import wraps
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
from models.job import User, UserRole


def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):

        verify_jwt_in_request()

        user_id = get_jwt_identity()
        user = User.query.get(user_id)

        if not user or user.role != UserRole.ADMIN:
            return {
                "error": "Admin access required",
                "status_code": 403
            }, 403

        return fn(*args, **kwargs)

    return wrapper