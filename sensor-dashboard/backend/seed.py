import random
from datetime import datetime, timedelta

from werkzeug.security import generate_password_hash

from app import create_app
from app.extensions import db
from app.models import Measurement, MeasurementCategory, Sensor, User


def seed_data():
    app = create_app()

    with app.app_context():
        db.drop_all()
        db.create_all()

        temperature = MeasurementCategory(name="temperature", unit="C")
        humidity = MeasurementCategory(name="humidity", unit="%")
        db.session.add_all([temperature, humidity])

        admin = User(
            username="admin",
            password_hash=generate_password_hash("admin123"),
            full_name="System Admin",
            email="admin@example.com",
            role="admin",
        )
        user = User(
            username="user",
            password_hash=generate_password_hash("user123"),
            full_name="Normal User",
            email="user@example.com",
            role="user",
        )
        db.session.add_all([admin, user])

        sensors = [
            Sensor(
                name="S-ALPHA",
                description="Main hall sensor",
                is_active=True,
                categories=[temperature, humidity],
            ),
            Sensor(
                name="S-BETA",
                description="Server room sensor",
                is_active=True,
                categories=[temperature],
            ),
            Sensor(
                name="S-GAMMA",
                description="Warehouse sensor",
                is_active=False,
                categories=[humidity],
            ),
            Sensor(
                name="S-DELTA",
                description="Outdoor sensor",
                is_active=True,
                categories=[temperature, humidity],
            ),
        ]
        db.session.add_all(sensors)
        db.session.flush()

        random.seed(42)
        now = datetime.utcnow()
        measurements = []

        for sensor in sensors:
            for category in sensor.categories:
                base = 22.0 if category.name == "temperature" else 45.0
                for hour_offset in range(0, 48):
                    recorded_at = now - timedelta(hours=hour_offset)
                    value = base + random.uniform(-3.5, 3.5)
                    measurements.append(
                        Measurement(
                            sensor_id=sensor.id,
                            category_id=category.id,
                            value=round(value, 2),
                            recorded_at=recorded_at,
                        )
                    )
                for day_offset in range(2, 14):
                    recorded_at = now - timedelta(days=day_offset)
                    value = base + random.uniform(-4.0, 4.0)
                    measurements.append(
                        Measurement(
                            sensor_id=sensor.id,
                            category_id=category.id,
                            value=round(value, 2),
                            recorded_at=recorded_at,
                        )
                    )

        db.session.add_all(measurements)
        db.session.commit()


if __name__ == "__main__":
    seed_data()
