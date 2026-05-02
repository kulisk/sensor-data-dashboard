from flask import Blueprint, jsonify, request, current_app

from datetime import datetime

from ..extensions import db
from ..models import Measurement, MeasurementCategory, Sensor
from ..utils import parse_iso_timestamp

bp = Blueprint("ingest", __name__, url_prefix="/api/ingest")


@bp.post("")
def ingest_measurement():
    api_key = request.headers.get("X-API-Key")
    if not api_key or api_key != current_app.config["INGEST_API_KEY"]:
        return jsonify({"error": "Unauthorized"}), 401

    payload = request.get_json(silent=True) or {}
    sensor_id = payload.get("sensor_id")
    category_name = payload.get("category")
    value = payload.get("value")
    recorded_at = parse_iso_timestamp(payload.get("recorded_at")) or datetime.utcnow()

    if not all([sensor_id, category_name, value is not None]):
        return jsonify({"error": "Missing required fields"}), 400

    sensor = Sensor.query.get(sensor_id)
    if not sensor:
        return jsonify({"error": "Sensor not found"}), 404

    category = MeasurementCategory.query.filter_by(name=category_name).first()
    if not category:
        return jsonify({"error": "Category not found"}), 404

    if category not in sensor.categories:
        return jsonify({"error": "Sensor is not linked to this category"}), 400

    measurement = Measurement(
        sensor_id=sensor.id,
        category_id=category.id,
        value=float(value),
        recorded_at=recorded_at,
    )
    db.session.add(measurement)
    db.session.commit()

    return jsonify({"measurement": measurement.to_dict()}), 201
