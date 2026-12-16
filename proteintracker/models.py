from datetime import datetime, timezone

from proteintracker.extensions import db


class FoodEntry(db.Model):
    __tablename__ = "food_entries"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    name = db.Column(db.String(255), nullable=False)
    protein_grams = db.Column(db.Numeric(8, 2), nullable=False)
    quantity = db.Column(db.Numeric(8, 2), nullable=False)
    serving_unit = db.Column(db.String(50), nullable=True)

    eaten_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    notes = db.Column(db.Text, nullable=True)

    user = db.relationship(
        "User",
        back_populates="food_entries"
    )


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)

    email = db.Column(
        db.String(255),
        unique=True,
        nullable=False
    )

    password_hash = db.Column(
        db.String(255),
        nullable=False
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc)
    )

    role = db.Column(
        db.String(20),
        nullable=False,
        default="user"
    )

    food_entries = db.relationship(
        "FoodEntry",
        back_populates="user"
    )

    def __repr__(self):
        return f"<User {self.email}>"
