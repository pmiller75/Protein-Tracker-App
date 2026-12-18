from datetime import datetime, timezone

from werkzeug.security import generate_password_hash, check_password_hash

from proteintracker.extensions import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)

    email = db.Column(
        db.String(255),
        unique=True,
        nullable=False,
        index=True
    )

    role = db.Column(
        db.String(20),
        nullable=False,
        default="user"
    )

    password_hash = db.Column(db.String(255), nullable=False)
    
    daily_protein_goal = db.Column(
        db.Float,
        nullable=False,
        default=150.0
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    food_entries = db.relationship(
        "FoodEntry",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    def __init__(self, **kwargs):
        if "email" in kwargs and kwargs["email"]:
            kwargs["email"] = kwargs["email"].strip().lower()

        super().__init__(**kwargs)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)



class FoodEntry(db.Model):
    __tablename__ = "food_entries"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    name = db.Column(db.String(255), nullable=False)

    protein_grams = db.Column(
        db.Float,
        nullable=False
    )

    quantity = db.Column(
        db.Float,
        nullable=False,
        default=1.0
    )

    serving_unit = db.Column(db.String(100), nullable=True)

    notes = db.Column(db.Text, nullable=True)

    eaten_at = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True
    )

    user = db.relationship(
        "User",
        back_populates="food_entries"
    )
