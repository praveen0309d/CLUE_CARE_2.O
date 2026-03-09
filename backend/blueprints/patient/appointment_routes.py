from flask import Blueprint, request, jsonify
from db.database import appointments, doctors, specialties, patients
import jwt
import os
from bson import ObjectId
from datetime import datetime
import uuid

appointment_bp = Blueprint("appointment_bp", __name__)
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

@appointment_bp.route("/appointments/specialties", methods=["GET"])
def get_specialties():
    data = list(specialties.find({}, {"name": 1, "icon": 1}))
    # _id is often a string or ObjectId. Format for frontend.
    for spec in data:
        spec["_id"] = str(spec["_id"])
    return jsonify(data)

@appointment_bp.route("/appointments/doctors/<specialty_id>", methods=["GET"])
def get_doctors_by_specialty(specialty_id):
    # Depending on seed_data, specialty_id could be "cardiology_id"
    doctor_list = list(doctors.find({"specialty_id": specialty_id}, {"_id": 0, "password": 0}))
    return jsonify(doctor_list)

@appointment_bp.route("/appointments/book", methods=["POST"])
def book_appointment():
    user = get_user_from_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    data = request.json
    appointment = {
        "appointment_id": "APT" + str(uuid.uuid4())[:6].upper(),
        "patient_id": user.get("patiid", "PAT001"), # Fallback if PATIID missing
        "doctor_id": data.get("doctor_id"),
        "specialty_id": data.get("specialty_id"),
        "appointment_date": data.get("date"),
        "appointment_time": data.get("time"),
        "hospital": data.get("hospital", "City Medical Center"),
        "status": "scheduled",
        "created_at": datetime.utcnow()
    }

    appointments.insert_one(appointment)
    
    appointment.pop("_id", None)
    return jsonify({
        "message": "Appointment booked successfully",
        "appointment": appointment
    })

@appointment_bp.route("/appointments", methods=["GET"])
def get_appointments():
    user = get_user_from_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401
        
    patient_id = user.get("patiid", "PAT001")
    
    # Sort descending by creation date as an approximation for upcoming
    user_appointments = list(appointments.find({"patient_id": patient_id}, {"_id": 0}).sort("created_at", -1))
    
    for apt in user_appointments:
        doc = doctors.find_one({"doctor_id": apt["doctor_id"]}, {"_id": 0, "name": 1, "profile_image": 1, "specialty_id": 1, "experience": 1})
        if doc:
            apt["doctor_name"] = doc.get("name")
            apt["doctor_image"] = doc.get("profile_image")
            
            spec = specialties.find_one({"_id": doc.get("specialty_id")})
            if spec:
                apt["specialty_name"] = spec.get("name")
            else:
                apt["specialty_name"] = doc.get("specialty_id")
                
    return jsonify(user_appointments)

@appointment_bp.route("/appointments/cancel/<appointment_id>", methods=["PUT"])
def cancel_appointment(appointment_id):
    user = get_user_from_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    patient_id = user.get("patiid", "PAT001")
    appointments.update_one(
        {"appointment_id": appointment_id, "patient_id": patient_id},
        {"$set": {"status": "cancelled"}}
    )
    return jsonify({"message": "Appointment cancelled"})
