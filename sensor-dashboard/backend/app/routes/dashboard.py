from datetime import datetime, timedelta

from flask import Blueprint, jsonify
from flask_login import login_required
from sqlalchemy import distinct, func

from ..extensions import db
from ..models import Measurement, MeasurementCategory, Sensor, User, sensor_categories
from ..utils import admin_required

bp = Blueprint("dashboard", __name__, url_prefix="/api/dashboard")


@bp.get("/summary")
@login_required
def summary():
    total_sensors = db.session.query(func.count(Sensor.id)).scalar()
    active_sensors = (
        db.session.query(func.count(Sensor.id)).filter(Sensor.is_active.is_(True)).scalar()
    )
    total_users = db.session.query(func.count(User.id)).scalar()

    since = datetime.utcnow() - timedelta(hours=24)
    avg_rows = (
        db.session.query(MeasurementCategory.name, func.avg(Measurement.value))
        .join(Measurement, Measurement.category_id == MeasurementCategory.id)
        .filter(Measurement.recorded_at >= since)
        .group_by(MeasurementCategory.name)
        .all()
    )
    avg_by_category = {name: round(value or 0, 2) for name, value in avg_rows}

    return jsonify(
        {
            "total_sensors": total_sensors,
            "active_sensors": active_sensors,
            "total_users": total_users,
            "avg_by_category": avg_by_category,
        }
    )


@bp.get("/charts")
@login_required
def charts():
    sensor_counts = (
        db.session.query(
            MeasurementCategory.name,
            func.count(distinct(sensor_categories.c.sensor_id)),
        )
        .outerjoin(
            sensor_categories,
            sensor_categories.c.category_id == MeasurementCategory.id,
        )
        .group_by(MeasurementCategory.name)
        .all()
    )
    sensors_by_category = [
        {"label": name, "value": count} for name, count in sensor_counts
    ]

    since = datetime.utcnow() - timedelta(days=7)
    bucket = func.date_trunc("day", Measurement.recorded_at).label("bucket")
    rows = (
        db.session.query(bucket, MeasurementCategory.name, func.avg(Measurement.value))
        .join(MeasurementCategory, Measurement.category_id == MeasurementCategory.id)
        .filter(Measurement.recorded_at >= since)
        .group_by(bucket, MeasurementCategory.name)
        .order_by(bucket)
        .all()
    )

    series_map = {}
    for bucket_value, category_name, avg_value in rows:
        key = bucket_value.date().isoformat()
        if key not in series_map:
            series_map[key] = {"date": key}
        series_map[key][category_name] = round(avg_value or 0, 2)

    series = [series_map[key] for key in sorted(series_map.keys())]

    return jsonify({"sensors_by_category": sensors_by_category, "series": series})


@bp.get("/active-users")
@admin_required
def active_users():
    threshold = datetime.utcnow() - timedelta(minutes=15)
    users = User.query.filter(User.last_seen_at >= threshold).all()
    return jsonify({"users": [user.to_dict() for user in users]})
