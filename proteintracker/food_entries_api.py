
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

    # 1. Read pagination parameters with defaults
    page = request.args.get("page", default=1)
    per_page = request.args.get("per_page", default=10)

    # 2. Convert pagination parameters to integers
    try:
        page = int(page)
        per_page = int(per_page)

    except (ValueError, TypeError):
        return jsonify({
            "error": "bad_request",
            "message": "page and per_page must be integers."
        }), 400

    # 3. Validate page
    if page < 1:
        return jsonify({
            "error": "bad_request",
            "message": "page must be a positive integer."
        }), 400

    # 4. Validate per_page
    if per_page < 1:
        return jsonify({
            "error": "bad_request",
            "message": "per_page must be a positive integer."
        }), 400

    if per_page > 50:
        return jsonify({
            "error": "bad_request",
            "message": "per_page cannot exceed 50."
        }), 400


    # 5. Build a base query scoped to the authenticated user
    base_query = FoodEntry.query.filter_by(
        user_id=g.current_user_id
    ).order_by(FoodEntry.id.asc())

    # 6. Calculate the total number of entries for this user
    total = base_query.count()

    # 7. Calculate the total number of pages
    pages = (total + per_page - 1) // per_page

    # 8. Calculate the offset for the requested page
    offset = (page - 1) * per_page

    # 9. Retrieve only the entries for the requested page
    entries = base_query.offset(offset).limit(per_page).all()

    # 10. Convert the current page entries into JSON-friendly dictionaries
    items = []

    for entry in entries:
        items.append({
            "id": entry.id,
            "user_id": entry.user_id,
            "name": entry.name,
            "protein_grams": float(entry.protein_grams),
            "quantity": float(entry.quantity),
            "serving_unit": entry.serving_unit,
            "eaten_at": entry.eaten_at.isoformat() if entry.eaten_at else None,
            "notes": entry.notes
        })

    # 11. Return paginated results and metadata
    return jsonify({
        "items": items,
        "pagination": {
            "page": page,
            "per_page": per_page,
            "total": total,
            "pages": pages,
            "has_next": page < pages,
            "has_prev": page > 1 and page <= pages
        }
    }), 200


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

    # Check whether the authenticated user owns this entry
    if entry.user_id != g.current_user_id:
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



@food_entries_bp.route("/food-entries/<int:entry_id>", methods=["PATCH"])
@require_auth
def update_food_entry(entry_id):

    # 1. Look up the food entry
    entry = FoodEntry.query.get(entry_id)

    if not entry:
        return jsonify({
            "error": "not_found",
            "message": "Food entry not found."
        }), 404

# 2. Check whether the authenticated user owns this entry
    if entry.user_id != g.current_user_id:
     return jsonify({
        "error": "forbidden",
        "message": "You do not have permission to modify this food entry."
    }), 403

    # 3. Read JSON request body
    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data:
        return jsonify({
            "error": "bad_request",
            "message": "Request body must contain a valid JSON object."
        }), 400

    # 4. Define allowed fields and update only supplied fields
    allowed_fields = [
        "name",
        "protein_grams",
        "quantity",
        "serving_unit",
        "notes",
        "eaten_at"
    ]

    for field in allowed_fields:

        if field not in data:
            continue

        value = data[field]

        if field == "name":
            if not isinstance(value, str) or not value.strip():
                return jsonify({
                    "error": "bad_request",
                    "message": "Name must be a non-empty string."
                }), 400

        elif field == "protein_grams":
            try:
                from decimal import Decimal, InvalidOperation

                value = Decimal(str(value))

                if not value.is_finite() or value < 0:
                    raise ValueError()

            except (InvalidOperation, ValueError, TypeError):
                return jsonify({
                    "error": "bad_request",
                    "message": "protein_grams must be a valid non-negative number."
                }), 400

        elif field == "quantity":
            try:
                from decimal import Decimal, InvalidOperation

                value = Decimal(str(value))

                if not value.is_finite() or value <= 0:
                    raise ValueError()

            except (InvalidOperation, ValueError, TypeError):
                return jsonify({
                    "error": "bad_request",
                    "message": "quantity must be a valid positive number."
                }), 400

        elif field == "serving_unit":
            if value is not None and not isinstance(value, str):
                return jsonify({
                    "error": "bad_request",
                    "message": "serving_unit must be a string or null."
                }), 400

        elif field == "notes":
            if value is not None and not isinstance(value, str):
                return jsonify({
                    "error": "bad_request",
                    "message": "notes must be a string or null."
                }), 400

        elif field == "eaten_at":
            if not isinstance(value, str):
                return jsonify({
                    "error": "bad_request",
                    "message": "eaten_at must be a valid ISO datetime string."
                }), 400

            try:
                from datetime import datetime
                value = datetime.fromisoformat(value.replace("Z", "+00:00"))
            except ValueError:
                return jsonify({
                    "error": "bad_request",
                    "message": "eaten_at must be a valid ISO datetime string."
                }), 400

        setattr(entry, field, value)

    # 5. Save changes
    try:
        db.session.commit()

    except Exception:
        db.session.rollback()

        return jsonify({
            "error": "database_error",
            "message": "Could not update food entry."
        }), 500

    # 6. Return updated food entry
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



# DELETE FOOD ENTRY
@food_entries_bp.route("/food-entries/<int:entry_id>", methods=["DELETE"])
@require_auth
def delete_food_entry(entry_id):

    # 1. Look up the food entry by ID
    entry = FoodEntry.query.get(entry_id)

    # 2. Return 404 if the entry doesn't exist
    if not entry:
        return jsonify({
            "error": "not_found",
            "message": "Food entry not found."
        }), 404

    # 3. Check whether the authenticated user owns this entry
    if entry.user_id != g.current_user_id:
        return jsonify({
            "error": "not_found",
            "message": "Food entry not found."
        }), 404

    # 4. Delete the entry and commit the transaction
    try:
        db.session.delete(entry)
        db.session.commit()

    except Exception:
        import logging

        logging.exception("FoodEntry creation failed")
        db.session.rollback()

        return jsonify({
            "error": "database_error",
            "message": "Could not create food entry."
        }), 500

    # 5. Return 204 No Content
    return "", 204
