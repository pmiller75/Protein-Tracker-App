
from functools import wraps

import jwt

from flask import request, jsonify, current_app, g

from proteintracker.models import User
from proteintracker.extensions import db


def require_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):

        # 1. Read Authorization header
        auth_header = request.headers.get("Authorization")

        if not auth_header:
            return jsonify({
                "error": "missing_token",
                "message": "Authorization header is required."
            }), 401

        # 2. Check Bearer format
        parts = auth_header.split()

        if len(parts) != 2 or parts[0].lower() != "bearer":
            return jsonify({
                "error": "invalid_authorization_header",
                "message": "Authorization header must use Bearer token format."
            }), 401

        token = parts[1]

        # 3. Decode and verify JWT
        try:
            payload = jwt.decode(
                token,
                current_app.config["JWT_SECRET"],
                algorithms=["HS256"]
            )

        except jwt.ExpiredSignatureError:
            return jsonify({
                "error": "token_expired",
                "message": "Your access token has expired."
            }), 401

        except jwt.InvalidTokenError:
            return jsonify({
                "error": "invalid_token",
                "message": "Access token is invalid."
            }), 401

        except Exception:
            return jsonify({
                "error": "authentication_failed",
                "message": "Authentication could not be completed."
            }), 401

        # 4. Extract user identity
        user_id = payload.get("sub")

        try:
            if isinstance(user_id, bool):
                raise ValueError()

            user_id = int(user_id)

            if user_id <= 0:
                raise ValueError()

        except (TypeError, ValueError):
            return jsonify({
                "error": "invalid_token_subject",
                "message": "Token contains an invalid user identity."
            }), 401

        # 5. Verify user still exists
        user = db.session.get(User, user_id)

        if user is None:
            return jsonify({
                "error": "user_not_found",
                "message": "User account no longer exists."
            }), 401

        # 6. Store authenticated user
        g.current_user = user
        g.current_user_id = user.id

        # 7. Continue to original route
        return f(*args, **kwargs)

    return decorated
