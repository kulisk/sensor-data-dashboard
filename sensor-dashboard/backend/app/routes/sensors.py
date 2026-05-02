from flask import Blueprint, jsonify, request
from flask_login import login_required
from sqlalchemy.exc import IntegrityError

from ..extensions import db
from ..models import MeasurementCategory, Sensor
from ..utils import admin_required

bp = Blueprint("sensors", __name__, url_prefix="/api/sensors")


def _get_categories(category_ids):
    if not category_ids:
        return None, {"error": "At least one category is required"}

    categories = MeasurementCategory.query.filter(
        MeasurementCategory.id.in_(category_ids)
    ).all()
    if len(categories) != len(category_ids):
        return None, {"error": "Invalid category selection"}
    return categories, None


@bp.get("")
@login_required
def list_sensors():
    sensors = Sensor.query.order_by(Sensor.name).all()
    return jsonify({"sensors": [sensor.to_dict() for sensor in sensors]})


@bp.post("")
@admin_required
def create_sensor():
    payload = request.get_json(silent=True) or {}
    name = payload.get("name")
    description = payload.get("description")
    category_ids = payload.get("category_ids") or []
    is_active = payload.get("is_active", True)

    if not name or not description:
        return jsonify({"error": "Missing required fields"}), 400

    categories, error = _get_categories(category_ids)
    if error:
        return jsonify(error), 400

    sensor = Sensor(name=name, description=description, is_active=is_active)
    sensor.categories = categories
    db.session.add(sensor)

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Sensor name must be unique"}), 409

    return jsonify({"sensor": sensor.to_dict()}), 201


@bp.get("/<int:sensor_id>")
@login_required
def get_sensor(sensor_id):
    sensor = Sensor.query.get_or_404(sensor_id)
    return jsonify({"sensor": sensor.to_dict()})


@bp.put("/<int:sensor_id>")
@admin_required
def update_sensor(sensor_id):
    sensor = Sensor.query.get_or_404(sensor_id)
    payload = request.get_json(silent=True) or {}

    if "name" in payload:
        sensor.name = payload["name"]
    if "description" in payload:
        sensor.description = payload["description"]
    if "is_active" in payload:
        sensor.is_active = bool(payload["is_active"])
    if "category_ids" in payload:
        category_ids = payload.get("category_ids") or []
        categories, error = _get_categories(category_ids)
        if error:
            return jsonify(error), 400
        sensor.categories = categories

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Sensor name must be unique"}), 409

    return jsonify({"sensor": sensor.to_dict()})


@bp.delete("/<int:sensor_id>")
@admin_required
def delete_sensor(sensor_id):
    sensor = Sensor.query.get_or_404(sensor_id)
    db.session.delete(sensor)
    db.session.commit()
    return jsonify({"status": "deleted"})
