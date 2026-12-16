
import os

from flask import Flask, jsonify
from proteintracker.extensions import db, migrate
from proteintracker.routes.main import bp
from proteintracker.food_entries_api import food_entries_bp
from proteintracker.auth import auth_bp
from proteintracker.routes.users import users_bp

def create_app():
    app = Flask(__name__)

    config_name = os.environ.get("FLASK_ENV", "development")

    from config import config_map

    app.config.from_object(config_map[config_name])

    # Register blueprints
    app.register_blueprint(auth_bp, url_prefix="/api")
    app.register_blueprint(food_entries_bp, url_prefix="/api")
    app.register_blueprint(users_bp)
    app.register_blueprint(bp)

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)

    # Import models for Flask-Migrate
    from proteintracker import models

    # 400 Bad Request
    @app.errorhandler(400)
    def handle_bad_request(error):
        return jsonify({
            "error": "bad_request",
            "message": "Request body is invalid."
        }), 400

    # 401 Unauthorized
    @app.errorhandler(401)
    def handle_unauthorized(error):
        return jsonify({
            "error": "unauthenticated",
            "message": "Authentication is required."
        }), 401

    # 403 Forbidden
    @app.errorhandler(403)
    def handle_forbidden(error):
        return jsonify({
            "error": "forbidden",
            "message": "You do not have permission to access this resource."
        }), 403

    # 404 Not Found
    @app.errorhandler(404)
    def handle_not_found(error):
        return jsonify({
            "error": "not_found",
            "message": "The requested resource was not found."
        }), 404

    # 405 Method Not Allowed
    @app.errorhandler(405)
    def handle_method_not_allowed(error):
        return jsonify({
            "error": "method_not_allowed",
            "message": "The requested method is not allowed for this resource."
        }), 405

    # 500 Internal Server Error
    @app.errorhandler(500)
    def handle_internal_server_error(error):
        db.session.rollback()
        return jsonify({
            "error": "server_error",
            "message": "An unexpected server error occurred."
        }), 500

    return app
