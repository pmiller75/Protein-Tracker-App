
from flask import Flask
import os

from proteintracker.extensions import db, migrate
from proteintracker.routes import bp
from proteintracker.routes.users import users_bp
from proteintracker.auth import auth_bp
from proteintracker.food_entries_api import food_entries_bp

from proteintracker import models
from config import config_map


def create_app(config_name=None):
    if config_name is None:
        config_name = os.getenv("FLASK_CONFIG", "development")

    app = Flask(__name__)

    config_class = config_map[config_name]
    app.config.from_object(config_class)

    if hasattr(config_class, "init_app"):
        config_class.init_app(app)

    app.config["CONFIG_NAME"] = config_name

    db.init_app(app)
    migrate.init_app(app, db)

    app.register_blueprint(bp)
    app.register_blueprint(auth_bp, url_prefix="/api")
    app.register_blueprint(users_bp, url_prefix="/api")
    app.register_blueprint(food_entries_bp, url_prefix="/api")

    return app
