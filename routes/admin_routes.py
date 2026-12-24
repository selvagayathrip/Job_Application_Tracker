from flask_jwt_extended import create_access_token
from flask import jsonify
from flask_openapi3 import APIBlueprint
from pydantic import BaseModel
from models.job import User
from models.job import User, AuditLog
from flask_jwt_extended import get_jwt_identity
from utils.decorators import admin_required
from extensions import db
admin_bp = APIBlueprint(
    "admin",
    __name__,
    url_prefix="/api/admin"
)
class UserPath(BaseModel):
    user_id: int
class UserBody(BaseModel):
    user_id: int
@admin_bp.get("/users")
@admin_required
def list_users():
    users = User.query.all()
    return jsonify({
        "users": [
            {
                "id": user.id,
                "username": user.username,
                "email": user.email,
                "role": user.role.value
            }
            for user in users
        ]
    }), 200
@admin_bp.post("/impersonate")
@admin_required
def impersonate(body: UserBody):

    admin_id = get_jwt_identity()

    user = db.session.get(User, body.user_id)

    if not user:
        return jsonify({
            "error": "User not found"
        }), 404

    audit = AuditLog(
        admin_id=int(admin_id),
        target_user_id=user.id,
        action="IMPERSONATE_USER",
        details=f"Admin impersonated user {user.username}"
    )

    db.session.add(audit)
    db.session.commit()

    access_token = create_access_token(
        identity=str(user.id)
    )

    return jsonify({
        "message": "User impersonation successful",
        "user_id": user.id,
        "username": user.username,
        "access_token": access_token
    }), 200
@admin_bp.delete("/users")
@admin_required
def delete_user(body: UserBody):

    admin_id = get_jwt_identity()

    user = db.session.get(User, body.user_id)

    if not user:
        return jsonify({
            "error": "User not found"
        }), 404

    audit = AuditLog(
        admin_id=int(admin_id),
        target_user_id=user.id,
        action="DELETE_USER",
        details=f"Admin deleted user {user.username}"
    )

    db.session.add(audit)
    db.session.delete(user)
    db.session.commit()

    return jsonify({
        "message": "User deleted successfully",
        "user_id": body.user_id
    }), 200
@admin_bp.get("/audit-logs")
@admin_required
def get_audit_logs():

    logs = AuditLog.query.order_by(
        AuditLog.created_at.desc()
    ).all()

    return jsonify({
        "audit_logs": [
            {
                "id": log.id,
                "admin_id": log.admin_id,
                "target_user_id": log.target_user_id,
                "action": log.action,
                "details": log.details,
                "created_at": log.created_at.isoformat()
            }
            for log in logs
        ]
    }), 200