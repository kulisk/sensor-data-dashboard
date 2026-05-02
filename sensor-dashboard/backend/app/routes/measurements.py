from flask import Blueprint, jsonify, request
from flask_login import login_required
from sqlalchemy import func

from ..extensions import db
from ..models import Measurement, MeasurementCategory, Sensor

bp = Blueprint("measurements", __name__, url_prefix="/api/sensors")


@bp.get("/<int:sensor_id>/measurements")
@login_required
def sensor_measurements(sensor_id):
    sensor = Sensor.query.get_or_404(sensor_id)
    granularity = request.args.get("granularity", "day")
    category_name = request.args.get("category")

    if granularity not in {"hour", "day", "month"}:
        return jsonify({"error": "Invalid granularity"}), 400

    bucket = func.date_trunc(granularity, Measurement.recorded_at).label("bucket")

    query = (
        db.session.query(bucket, func.avg(Measurement.value))
        .join(MeasurementCategory, Measurement.category_id == MeasurementCategory.id)
        .filter(Measurement.sensor_id == sensor.id)
    )

    if category_name:
        query = query.filter(MeasurementCategory.name == category_name)

    rows = query.group_by(bucket).order_by(bucket).all()

    data = [
        {"timestamp": bucket_value.isoformat(), "value": round(avg_value or 0, 2)}
        for bucket_value, avg_value in rows
    ]

    return jsonify({"sensor": sensor.to_dict(), "data": data})
