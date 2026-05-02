from flask import Blueprint, jsonify
from flask_login import login_required

from ..models import MeasurementCategory

bp = Blueprint("categories", __name__, url_prefix="/api/categories")


@bp.get("")
@login_required
def list_categories():
    categories = MeasurementCategory.query.order_by(MeasurementCategory.name).all()
    return jsonify({"categories": [category.to_dict() for category in categories]})
