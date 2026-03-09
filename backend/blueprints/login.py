from flask import Blueprint, request, jsonify
from db.database import patients, doctors, nurses, admins
import jwt
import datetime
import os

login_bp = Blueprint("login", __name__)

SECRET_KEY = os.getenv("SECRET_KEY", "cluecare_secret")


@login_bp.route("/login", methods=["POST"])
def login():

    data = request.get_json()

    role = data.get("role")
    email = data.get("email")
    password = data.get("password")

    if not email or not password or not role:
        return jsonify({"error": "Missing fields"}), 400

    # Choose collection based on role
    if role == "patient":
        user = patients.find_one({"email": email})

    elif role == "doctor":
        user = doctors.find_one({"email": email})

    elif role == "nurse":
        user = nurses.find_one({"email": email})

    elif role == "admin":
        user = admins.find_one({"email": email})

    else:
        return jsonify({"error": "Invalid role"}), 400

    if not user:
        return jsonify({"error": "User not found"}), 404

    if user["password"] != password:
        return jsonify({"error": "Invalid password"}), 401

    token = jwt.encode(
        {
            "user_id": str(user["_id"]),
            "role": role,
            "exp": datetime.datetime.utcnow() + datetime.timedelta(days=1),
        },
        SECRET_KEY,
        algorithm="HS256",
    )

    return jsonify(
        {
            "message": "Login successful",
            "token": token,
            "role": role,
            "name": user.get("name"),
            "email": user.get("email"),
        }
    )