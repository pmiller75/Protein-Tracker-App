
from flask import Blueprint, jsonify, request, g
from proteintracker.extensions import db
from proteintracker.models import User
from proteintracker.auth_utils import require_auth

users_bp = Blueprint("users", __name__)


@users_bp.route("/users/me", methods=["GET"])
@require_auth
def get_my_profile():
    # Load the authenticated patient
    user = User.query.get(g.current_user_id)

    # Check that the user exists
    if not user:
        return jsonify({
            "error": "user_not_found",
            "message": "User profile not found."
        }), 404

    # Return only public profile information
    return jsonify({
        "id": user.id,
        "email": user.email,
        "created_at": user.created_at.isoformat()
    }), 200


@users_bp.route("/users/me", methods=["PATCH"])
@require_auth
def update_my_profile():

    # 1. Load the authenticated user
    user = User.query.get(g.current_user_id)

    if not user:
        return jsonify({
            "error": "user_not_found",
            "message": "User profile not found."
        }), 404

    # 2. Validate JSON request
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "invalid_request",
            "message": "Request body must be JSON."
        }), 400

    # 3. Only allow email updates
    if set(data.keys()) != {"email"}:
        return jsonify({
            "error": "invalid_fields",
            "message": "Only email can be updated."
        }), 400

    email = data.get("email")

    if not isinstance(email, str) or not email.strip():
        return jsonify({
            "error": "invalid_email",
            "message": "Email must be a non-empty string."
        }), 400

    # 4. Normalize email
    email = email.strip().lower()

    if len(email) > 255 or "@" not in email:
        return jsonify({
            "error": "invalid_email",
            "message": "Please provide a valid email address."
        }), 400

    # 5. Check whether another user already has this email
    existing_user = User.query.filter_by(email=email).first()

    if existing_user and existing_user.id != user.id:
        return jsonify({
            "error": "email_already_registered",
            "message": "An account with this email already exists."
        }), 409

    # 6. Update email
    user.email = email

    db.session.commit()

    # 7. Return updated public profile
    return jsonify({
        "id": user.id,
        "email": user.email,
        "created_at": user.created_at.isoformat()
    }), 200
