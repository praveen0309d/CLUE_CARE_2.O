from flask import Blueprint, request, jsonify
from db.database import (
    patients,
    appointments,
    prescriptions,
    lab_reports,
    medicine_reminders
)

import jwt
import os
from bson import ObjectId

profile_bp = Blueprint("profile_bp", __name__)

SECRET_KEY = os.getenv("SECRET_KEY", "cluecare_secret")


# -------------------------
# Helper: Get User from JWT
# -------------------------
def get_user_from_token():

    auth_header = request.headers.get("Authorization")

    if not auth_header:
        return None

    token = auth_header.replace("Bearer ", "")

    try:
        decoded = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])

        user_id = decoded["user_id"]

        user = patients.find_one({"_id": ObjectId(user_id)})

        return user

    except:
        return None


# -------------------------
# GET PROFILE + SUMMARY
# -------------------------
@profile_bp.route("/profile", methods=["GET"])
def get_profile():

    user = get_user_from_token()

    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    patient_id = user["patiid"]

    # Count data
    appointment_count = appointments.count_documents({"patient_id": patient_id})
    lab_report_count = lab_reports.count_documents({"patient_id": patient_id})
    prescription_count = prescriptions.count_documents({"patient_id": patient_id})
    active_meds_count = medicine_reminders.count_documents({"patient_id": patient_id})

    profile_data = {
        "_id": str(user["_id"]),
        "name": user.get("name"),
        "patiid": user.get("patiid"),
        "email": user.get("email"),
        "phone": user.get("phone"),
        "age": user.get("age"),
        "gender": user.get("gender"),
        "blood_group": user.get("blood_group"),
        "height": user.get("height"),
        "weight": user.get("weight"),
        "img_url": user.get("img_url"),
        "allergies": user.get("allergies", []),
        "chronic_diseases": user.get("chronic_diseases", []),
        "address": user.get("address"),
        "emergency_contact": user.get("emergency_contact"),

        # summary counts
        "appointments": appointment_count,
        "lab_reports": lab_report_count,
        "prescriptions": prescription_count,
        "active_meds": active_meds_count
    }

    return jsonify(profile_data)


@profile_bp.route("/profile", methods=["PUT"])
def update_profile():

    user = get_user_from_token()

    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    data = request.json

    update_data = {
        "name": data.get("name"),
        "phone": data.get("phone"),
        "email": data.get("email"),
        "address": data.get("address"),
        "height": data.get("height"),
        "weight": data.get("weight"),
        "allergies": data.get("allergies", []),
        "chronic_diseases": data.get("chronic_diseases", [])
    }

    patients.update_one(
        {"_id": user["_id"]},
        {"$set": update_data}
    )

    return jsonify({
        "message": "Profile updated successfully"
    })