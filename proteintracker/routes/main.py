
from flask import Blueprint, jsonify, request, g
from proteintracker.models import User
from proteintracker.extensions import db
from proteintracker.auth_utils import require_auth

bp = Blueprint("main", __name__)


@bp.route("/health", methods=["GET"])
@require_auth
def health():
    return {
        "status": "ok",
        "user_id": g.current_user_id
    }, 200



@bp.route("/admin/dashboard", methods=["GET"])
@require_auth
def admin_dashboard():

    # Load the authenticated user
    user = User.query.get(g.current_user_id)

    # Check that the user exists
    if not user:
        return jsonify({
            "error": "user_not_found",
            "message": "User not found."
        }), 404

    # Check administrator permissions
    if user.role != "admin":
        return jsonify({
            "error": "forbidden",
            "message": "Administrator access required."
        }), 403

    # Admin access granted
    return jsonify({
        "status": "ok",
        "message": "admin access granted"
    }), 200



@bp.route("/admin/test", methods=["GET"])
@require_auth
def admin_test():

    # Load the authenticated user from the database
    user = User.query.get(g.current_user_id)

    # Check that the user exists
    if not user:
        return jsonify({
            "error": "user_not_found",
            "message": "User not found."
        }), 404

    # Check the user's role
    if user.role != "admin":
        return jsonify({
            "error": "forbidden",
            "message": "Administrator access required."
        }), 403

    # Admin access granted
    return jsonify({
        "status": "ok",
        "message": "admin access granted"
    }), 200

