from flask import Blueprint

bp = Blueprint("main", __name__)

@bp.route("/health", methods=["GET"])
def health():
    return {"status": "ok"}, 200