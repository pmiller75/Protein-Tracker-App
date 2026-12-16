from flask import Blueprint, request, jsonify
from proteintracker.extensions import db
from proteintracker.models import User
from werkzeug.security import generate_password_hash, check_password_hash
from flask import current_app
from datetime import datetime, timedelta, timezone
import jwt

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True)

    # 1. Validate request body
    if not isinstance(data, dict):
        return jsonify({
            "error": "invalid_request",
            "message": "Request body must be JSON."
        }), 400

    email = data.get("email")
    password = data.get("password")

    # 2. Validate email type and presence
    if not isinstance(email, str) or not email.strip():
        return jsonify({
            "error": "invalid_email",
            "message": "Email is required and must be a non-empty string."
        }), 400

    # 3. Normalize email
    email = email.strip().lower()

    # 4. Validate email length
    if len(email) > 255:
        return jsonify({
            "error": "invalid_email",
            "message": "Email must not exceed 255 characters."
        }), 400

    # 5. Validate password type and presence
    if not isinstance(password, str) or not password.strip():
        return jsonify({
            "error": "invalid_password",
            "message": "Password is required and must be a non-empty string."
        }), 400

    # 6. Validate password length
    if len(password) < 8 or len(password) > 255:
        return jsonify({
            "error": "invalid_password",
            "message": "Password must be between 8 and 255 characters."
        }), 400

    # 7. Check for existing email
    existing_user = User.query.filter_by(email=email).first()

    if existing_user:
        return jsonify({
            "error": "email_already_registered",
            "message": "An account with this email already exists."
        }), 409

    # 8. Hash password
    hashed_password = generate_password_hash(password)

    # 9. Create user
    new_user = User(
        email=email,
        password_hash=hashed_password
    )

    db.session.add(new_user)
    db.session.commit()

    # 10. Return public user information
    return jsonify({
        "id": new_user.id,
        "email": new_user.email,
        "created_at": new_user.created_at.isoformat()
    }), 201

@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True)

    # 1. Validate request body
    if not isinstance(data, dict):
        return jsonify({
            "error": "invalid_request",
            "message": "Request body must be JSON."
        }), 400

    email = data.get("email")
    password = data.get("password")

    # 2. Validate required fields
    if not isinstance(email, str) or not email.strip():
        return jsonify({
            "error": "invalid_credentials",
            "message": "Invalid email or password."
        }), 401

    if not isinstance(password, str) or not password:
        return jsonify({
            "error": "invalid_credentials",
            "message": "Invalid email or password."
        }), 401

    # 3. Normalize email
    email = email.strip().lower()

    # 4. Look up user
    user = User.query.filter_by(email=email).first()

    # 5. Check password
    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({
            "error": "invalid_credentials",
            "message": "Invalid email or password."
        }), 401

    # 6. Build JWT expiration
    lifetime = current_app.config["JWT_ACCESS_TOKEN_LIFETIME_MINUTES"]

    expires_at = datetime.now(timezone.utc) + timedelta(minutes=lifetime)

    # 7. Build JWT payload
    payload = {
    "sub": str(user.id),
    "role": user.role,
    "exp": expires_at
}
    # 8. Sign JWT
    access_token = jwt.encode(
        payload,
        current_app.config["JWT_SECRET"],
        algorithm="HS256"
    )

    # 9. Return token
    return jsonify({
        "access_token": access_token
    }), 200