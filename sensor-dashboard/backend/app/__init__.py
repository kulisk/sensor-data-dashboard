from datetime import datetime, timedelta

from flask import Flask, jsonify
from flask_cors import CORS
from flask_login import current_user

from .config import Config
from .extensions import db, login_manager
from .models import User


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    origins = [origin.strip() for origin in app.config["CORS_ORIGINS"].split(",")]
    CORS(app, supports_credentials=True, origins=origins)

    db.init_app(app)
    login_manager.init_app(app)

    @login_manager.unauthorized_handler
    def unauthorized():
        return jsonify({"error": "Unauthorized"}), 401

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    from .routes import (
        auth,
        categories,
        dashboard,
        ingest,
        measurements,
        sensors,
        users,
    )

    app.register_blueprint(auth.bp)
    app.register_blueprint(categories.bp)
    app.register_blueprint(sensors.bp)
    app.register_blueprint(users.bp)
    app.register_blueprint(dashboard.bp)
    app.register_blueprint(measurements.bp)
    app.register_blueprint(ingest.bp)

    @app.before_request
    def update_last_seen():
        if current_user.is_authenticated:
            now = datetime.utcnow()
            if not current_user.last_seen_at or now - current_user.last_seen_at > timedelta(
                minutes=1
            ):
                current_user.last_seen_at = now
                db.session.commit()

    @app.route("/api/health")
    def health():
        return {"status": "ok"}

    @app.cli.command("init-db")
    def init_db():
        db.create_all()
        print("Database initialized.")

    @app.cli.command("seed")
    def seed():
        from seed import seed_data

        seed_data()
        print("Database seeded.")

    return app
