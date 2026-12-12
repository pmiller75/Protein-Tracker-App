
from flask import Blueprint, request, jsonify, g

from proteintracker.extensions import db
from proteintracker.models import FoodEntry
from proteintracker.auth_utils import require_auth


food_entries_bp = Blueprint("food_entries", __name__)


# CREATE FOOD ENTRY
@food_entries_bp.route("/food-entries", methods=["POST"])
@require_auth
def create_food_entry():

    # 1. Read JSON request body
    data = request.get_json()

    if not isinstance(data, dict):
        return jsonify({
            "error": "bad_request",
            "message": "Request body must be valid JSON."
        }), 400

    # 2. Validate required fields
    required_fields = ["name", "protein_grams", "quantity"]

    for field in required_fields:
        if field not in data or data[field] is None:
            return jsonify({
                "error": "bad_request",
                "message": f"Missing required field: {field}."
            }), 400

    # 3. Create entry using authenticated user's ID
    # Omit eaten_at so the model's default timestamp is used
    entry = FoodEntry(
        user_id=g.current_user_id,
        name=data["name"],
        protein_grams=data["protein_grams"],
        quantity=data["quantity"],
        serving_unit=data.get("serving_unit"),
        notes=data.get("notes")
    )

    # 4. Save to database
    try:
        db.session.add(entry)
        db.session.commit()

    except Exception:
        db.session.rollback()
        return jsonify({
            "error": "database_error",
            "message": "Could not create food entry."
        }), 500

    # 5. Return created entry
    return jsonify({
        "id": entry.id,
        "user_id": entry.user_id,
        "name": entry.name,
        "protein_grams": float(entry.protein_grams),
        "quantity": float(entry.quantity),
        "serving_unit": entry.serving_unit,
        "eaten_at": entry.eaten_at.isoformat() if entry.eaten_at else None,
        "notes": entry.notes
    }), 201


# GET ALL FOOD ENTRIES FOR AUTHENTICATED USER
@food_entries_bp.route("/food-entries", methods=["GET"])
@require_auth
def get_food_entries():

    # 1. Retrieve only the authenticated user's entries
    entries = FoodEntry.query.filter_by(
        user_id=g.current_user_id
    ).all()

    # 2. Convert entries into JSON-friendly dictionaries
    results = []

    for entry in entries:
        results.append({
            "id": entry.id,
            "user_id": entry.user_id,
            "name": entry.name,
            "protein_grams": float(entry.protein_grams),
            "quantity": float(entry.quantity),
            "serving_unit": entry.serving_unit,
            "eaten_at": entry.eaten_at.isoformat() if entry.eaten_at else None,
            "notes": entry.notes
        })

    # 3. Return the list of entries
    return jsonify(results), 200

@food_entries_bp.route("/food-entries/<int:entry_id>", methods=["GET"])
@require_auth
def get_food_entry(entry_id):

    # Look up the food entry by ID
    entry = FoodEntry.query.get(entry_id)

    # Return JSON 404 if the entry doesn't exist
    if not entry:
        return jsonify({
            "error": "not_found",
            "message": "Food entry not found."
        }), 404

    # Return the food entry
    return jsonify({
        "id": entry.id,
        "user_id": entry.user_id,
        "name": entry.name,
        "protein_grams": float(entry.protein_grams),
        "quantity": float(entry.quantity),
        "serving_unit": entry.serving_unit,
        "eaten_at": entry.eaten_at.isoformat() if entry.eaten_at else None,
        "notes": entry.notes
    }), 200