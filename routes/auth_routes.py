
from flask import Blueprint, request, jsonify
from datetime import datetime, timezone

from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
    jwt_required,
    get_jwt_identity,
    get_jwt,
    decode_token
)

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from models.job import User, TokenBlocklist
from extensions import db


auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


# REGISTER
@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json() or {}

    username = data.get("username")
    email = data.get("email")
    password = data.get("password")

    if not username or not email or not password:
        return jsonify({"error": "All fields are required"}), 400

    existing_user = User.query.filter_by(email=email).first()

    if existing_user:
        return jsonify({"error": "Email already registered"}), 409

    hashed_password = generate_password_hash(password)

    new_user = User(
        username=username,
        email=email,
        password_hash=hashed_password
    )

    db.session.add(new_user)
    db.session.commit()

    return jsonify({
        "message": "User registered successfully"
    }), 201


# LOGIN
@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json() or {}

    email = data.get("email")
    password = data.get("password")

    user = User.query.filter_by(email=email).first()

    if not user or not password or not check_password_hash(
        user.password_hash, password
    ):
        return jsonify({"error": "Invalid email or password"}), 401

    access_token = create_access_token(identity=str(user.id))
    refresh_token = create_refresh_token(identity=str(user.id))

    return jsonify({
        "message": "Login successful",
        "access_token": access_token,
        "refresh_token": refresh_token
    }), 200


# REFRESH TOKEN
@auth_bp.route("/refresh", methods=["POST"])
@jwt_required(refresh=True)
def refresh():
    user_id = get_jwt_identity()

    new_access_token = create_access_token(identity=user_id)

    return jsonify({
        "access_token": new_access_token
    }), 200


# LOGOUT
@auth_bp.route("/logout", methods=["POST"])
@jwt_required()
def logout():
    data = request.get_json(silent=True) or {}
    refresh_token = data.get("refresh_token")

    if not refresh_token:
        return jsonify({
            "error": "Refresh token is required"
        }), 400

    try:
        refresh_claims = decode_token(refresh_token)
    except Exception:
        return jsonify({
            "error": "Invalid refresh token"
        }), 401

    current_user_id = get_jwt_identity()

    if (
        refresh_claims.get("type") != "refresh"
        or refresh_claims.get("sub") != current_user_id
    ):
        return jsonify({
            "error": "Invalid refresh token"
        }), 401

    access_jti = get_jwt()["jti"]
    refresh_jti = refresh_claims["jti"]

    for jti in [access_jti, refresh_jti]:
        existing_token = TokenBlocklist.query.filter_by(
            jti=jti
        ).first()

        if not existing_token:
            blocked_token = TokenBlocklist(
                jti=jti,
                created_at=datetime.now(timezone.utc)
            )
            db.session.add(blocked_token)

    db.session.commit()

    return jsonify({
        "message": "Successfully logged out"
    }), 200
