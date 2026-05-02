from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash

from ..extensions import db
from ..models import User
from ..utils import admin_required

bp = Blueprint("users", __name__, url_prefix="/api/users")


@bp.get("")
@admin_required
def list_users():
    users = User.query.order_by(User.username).all()
    return jsonify({"users": [user.to_dict() for user in users]})


@bp.post("")
@admin_required
def create_user():
    payload = request.get_json(silent=True) or {}
    username = payload.get("username")
    password = payload.get("password")
    full_name = payload.get("full_name")
    email = payload.get("email")
    role = payload.get("role", "user")

    if not all([username, password, full_name, email]):
        return jsonify({"error": "Missing required fields"}), 400

    user = User(
        username=username,
        password_hash=generate_password_hash(password),
        full_name=full_name,
        email=email,
        role=role,
    )
    db.session.add(user)

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Username or email already exists"}), 409

    return jsonify({"user": user.to_dict()}), 201


@bp.put("/<int:user_id>")
@admin_required
def update_user(user_id):
    user = User.query.get_or_404(user_id)
    payload = request.get_json(silent=True) or {}

    if "username" in payload:
        user.username = payload["username"]
    if "full_name" in payload:
        user.full_name = payload["full_name"]
    if "email" in payload:
        user.email = payload["email"]
    if "role" in payload:
        user.role = payload["role"]
    if "is_active" in payload:
        user.is_active = bool(payload["is_active"])
    if payload.get("password"):
        user.password_hash = generate_password_hash(payload["password"])

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Username or email already exists"}), 409

    return jsonify({"user": user.to_dict()})


@bp.delete("/<int:user_id>")
@admin_required
def delete_user(user_id):
    user = User.query.get_or_404(user_id)

    if user.username == "admin":
        return jsonify({"error": "Cannot delete primary admin"}), 400

    db.session.delete(user)
    db.session.commit()
    return jsonify({"status": "deleted"})
