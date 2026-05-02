from datetime import datetime

from flask_login import UserMixin

from .extensions import db

sensor_categories = db.Table(
    "sensor_categories",
    db.Column("sensor_id", db.Integer, db.ForeignKey("sensors.id"), primary_key=True),
    db.Column(
        "category_id",
        db.Integer,
        db.ForeignKey("measurement_categories.id"),
        primary_key=True,
    ),
)


def _dt(value):
    return value.isoformat() if value else None


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    role = db.Column(db.String(20), nullable=False, default="user")
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    last_login_at = db.Column(db.DateTime)
    last_seen_at = db.Column(db.DateTime)

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "full_name": self.full_name,
            "email": self.email,
            "role": self.role,
            "is_active": self.is_active,
            "created_at": _dt(self.created_at),
            "last_login_at": _dt(self.last_login_at),
            "last_seen_at": _dt(self.last_seen_at),
        }


class Sensor(db.Model):
    __tablename__ = "sensors"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    description = db.Column(db.Text, nullable=False)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(
        db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    categories = db.relationship(
        "MeasurementCategory",
        secondary=sensor_categories,
        back_populates="sensors",
    )
    measurements = db.relationship(
        "Measurement", back_populates="sensor", cascade="all, delete-orphan"
    )

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "is_active": self.is_active,
            "created_at": _dt(self.created_at),
            "updated_at": _dt(self.updated_at),
            "categories": [category.to_dict() for category in self.categories],
        }


class MeasurementCategory(db.Model):
    __tablename__ = "measurement_categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(40), unique=True, nullable=False)
    unit = db.Column(db.String(16), nullable=False)

    sensors = db.relationship(
        "Sensor",
        secondary=sensor_categories,
        back_populates="categories",
    )

    def to_dict(self):
        return {"id": self.id, "name": self.name, "unit": self.unit}


class Measurement(db.Model):
    __tablename__ = "measurements"

    id = db.Column(db.Integer, primary_key=True)
    sensor_id = db.Column(db.Integer, db.ForeignKey("sensors.id"), nullable=False)
    category_id = db.Column(
        db.Integer, db.ForeignKey("measurement_categories.id"), nullable=False
    )
    value = db.Column(db.Float, nullable=False)
    recorded_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    sensor = db.relationship("Sensor", back_populates="measurements")
    category = db.relationship("MeasurementCategory")

    def to_dict(self):
        return {
            "id": self.id,
            "sensor_id": self.sensor_id,
            "category": self.category.to_dict() if self.category else None,
            "value": self.value,
            "recorded_at": _dt(self.recorded_at),
        }
