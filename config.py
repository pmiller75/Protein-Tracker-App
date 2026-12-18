
import os
from dotenv import load_dotenv

load_dotenv()


class BaseConfig:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key")
    JWT_SECRET = os.environ.get("JWT_SECRET", "dev-only-jwt-secret")

    JWT_ACCESS_TOKEN_LIFETIME_MINUTES = 60

    SQLALCHEMY_TRACK_MODIFICATIONS = False


class DevelopmentConfig(BaseConfig):
    DEBUG = True

    SQLALCHEMY_DATABASE_URI = (
        os.environ.get("DATABASE_URL") or "sqlite:///dev.db"
    )


class TestingConfig(BaseConfig):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"


class ProductionConfig(BaseConfig):
    DEBUG = False

    SECRET_KEY = os.environ.get("SECRET_KEY")
    JWT_SECRET = os.environ.get("JWT_SECRET")

    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL")

    @classmethod
    def init_app(cls, app):
        required = [
            "SECRET_KEY",
            "JWT_SECRET",
            "DATABASE_URL",
        ]

        missing = [
            key for key in required
            if not app.config.get(key)
        ]

        if missing:
            raise RuntimeError(
                "Missing production environment variables: "
                + ", ".join(missing)
            )

        if app.config["SECRET_KEY"] == app.config["JWT_SECRET"]:
            raise RuntimeError(
                "SECRET_KEY and JWT_SECRET must be different."
            )

        if len(app.config["SECRET_KEY"]) < 32:
            raise RuntimeError(
                "SECRET_KEY must contain at least 32 characters."
            )

        if len(app.config["JWT_SECRET"]) < 32:
            raise RuntimeError(
                "JWT_SECRET must contain at least 32 characters."
            )

        database_url = app.config["SQLALCHEMY_DATABASE_URI"]

        if database_url.startswith("postgresql://"):
            database_url = database_url.replace(
                "postgresql://",
                "postgresql+psycopg://",
                1
            )

        if not database_url.startswith(
            "postgresql+psycopg://"
        ):
            raise RuntimeError(
                "Production requires a PostgreSQL database."
            )

        app.config["SQLALCHEMY_DATABASE_URI"] = database_url


config_map = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}





