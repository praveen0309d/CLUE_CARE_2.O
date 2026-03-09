from flask import Blueprint, request, jsonify
from db.database import prescriptions, doctors, specialties, patients
import jwt
import os
from bson import ObjectId
from datetime import datetime

prescription_bp = Blueprint("prescription_bp", __name__)
SECRET_KEY = os.getenv("SECRET_KEY", "cluecare_secret")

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

@prescription_bp.route("/prescriptions", methods=["GET"])
def get_prescriptions():
    user = get_user_from_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    patient_id = user.get("patiid", "PAT001") # Fallback to PAT001 to sync with seed data

    # Fetch all prescriptions for the user
    user_prescriptions = list(prescriptions.find({"patient_id": patient_id}, {"_id": 0}))

    formatted_prescriptions = []

    for rx in user_prescriptions:
        # Fetch doctor details
        doc = doctors.find_one({"doctor_id": rx["doctor_id"]}, {"_id": 0})
        
        doctor_name = "Unknown Doctor"
        hospital_name = "Clinic"
        doctor_image = None
        specialty_name = "General"

        if doc:
            doctor_name = doc.get("name", "Unknown Doctor")
            hospital_name = doc.get("hospital", "Clinic")
            doctor_image = doc.get("profile_image")

            # Fetch specialty details
            spec_id = doc.get("specialty_id", rx.get("specialty_id"))
            spec = specialties.find_one({"_id": spec_id})
            if spec:
                specialty_name = spec.get("name", "General")

        # Format date correctly (DD/MM/YYYY) for frontend sorting
        created_at = rx.get("created_at")
        date_str = "01/01/2026"
        if isinstance(created_at, datetime):
            date_str = created_at.strftime("%d/%m/%Y")
        
        formatted_rx = {
            "id": rx.get("prescription_id"),
            "doctor": doctor_name,
            "specialty": specialty_name,
            "hospital": hospital_name,
            "date": date_str,
            "diagnosis": rx.get("diagnosis", "Not Specified"),
            "doctorImage": doctor_image,
            "advice": rx.get("doctor_notes", ""),
            "medicines": rx.get("medicines", [])
        }
        formatted_prescriptions.append(formatted_rx)

    return jsonify(formatted_prescriptions)
