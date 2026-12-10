from flask import Flask
from proteintracker.extensions import db, migrate
from proteintracker.routes import bp
from proteintracker.auth import auth_bp
from config import config_map

def create_app(config_name="development"):
    app = Flask(__name__)

    app.config.from_object(config_map[config_name])
    app.config["CONFIG_NAME"] = config_name

    db.init_app(app)
    migrate.init_app(app, db)

    app.register_blueprint(bp)
    app.register_blueprint(auth_bp, url_prefix="/api")

    print("CONFIG_NAME:", app.config["CONFIG_NAME"])
    print("SECRET_KEY length:", len(app.config["SECRET_KEY"]))

    from proteintracker import models

    return app

