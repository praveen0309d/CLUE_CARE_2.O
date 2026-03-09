from flask import Blueprint, request, jsonify
from db.database import medicine_reminders, prescriptions, doctors, patients
import jwt
import os
from bson import ObjectId
from datetime import datetime
import uuid

medicine_reminder_bp = Blueprint("medicine_reminder_bp", __name__)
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

@medicine_reminder_bp.route("/medicine-reminders", methods=["GET"])
def get_reminders():
    user = get_user_from_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401
    
    patient_id = user.get("patiid", "PAT001")
    reminders_cursor = medicine_reminders.find({"patient_id": patient_id})
    
    formatted_reminders = []
    for r in reminders_cursor:
        # Format times
        times = r.get("times", [])
        
        # In UI, it expects one item per time, so let's unroll times into separate reminder items if needed, 
        # or just take the first time for simplicity if we want to match the mock data exactly.
        # It's better to unroll.
        for t in times:
            t_str = str(t)
            try:
                # Convert 24hr HH:MM to 12hr HH:MM AM/PM
                parsed_t = datetime.strptime(t_str, "%H:%M")
                t_str = parsed_t.strftime("%I:%M %p")
            except:
                pass

            formatted_reminders.append({
                "id": f"{r.get('_id', str(uuid.uuid4()))}-{t}",
                "db_oid": str(r.get("_id", "")),
                "name": r.get("medicine_name", ""),
                "dosage": r.get("dosage", ""),
                "time": t_str,
                "instructions": r.get("notes", r.get("frequency", "After Food")),  # We will use notes
                "status": r.get("status", "Pending") # Add status field to db
            })

    return jsonify(formatted_reminders), 200

@medicine_reminder_bp.route("/medicine-reminders", methods=["POST"])
def add_reminder():
    user = get_user_from_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401
    
    patient_id = user.get("patiid", "PAT001")
    data = request.get_json()
    
    if not data:
        return jsonify({"error": "Invalid data"}), 400
        
    times = []
    if data.get("time"):
        # Convert 12hr back to HH:MM if needed, or just store as is.
        times.append(data.get("time"))
        
    new_reminder = {
        "reminder_id": f"REM-{str(uuid.uuid4())[:8]}",
        "patient_id": patient_id,
        "medicine_name": data.get("name", ""),
        "dosage": data.get("dosage", ""),
        "frequency": data.get("frequency", ""),
        "times": times, # Array of times
        "start_date": data.get("startDate", ""),
        "end_date": data.get("endDate", ""),
        "notes": data.get("notes", ""),
        "status": "Pending",
        "created_at": datetime.utcnow()
    }
    
    medicine_reminders.insert_one(new_reminder)
    return jsonify({"message": "Medicine reminder added successfully"}), 201

@medicine_reminder_bp.route("/medicine-reminders/<reminder_id>", methods=["PUT"])
def update_reminder_status(reminder_id):
    user = get_user_from_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401
        
    data = request.get_json()
    new_status = data.get("status", "Taken")
    
    try:
        medicine_reminders.update_one(
            {"_id": ObjectId(reminder_id)},
            {"$set": {"status": new_status}}
        )
        return jsonify({"message": "Status updated successfully"}), 200
    except:
        return jsonify({"error": "Invalid ID"}), 400

@medicine_reminder_bp.route("/medicine-reminders/<reminder_id>", methods=["DELETE"])
def delete_reminder(reminder_id):
    user = get_user_from_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401
        
    try:
        medicine_reminders.delete_one({"_id": ObjectId(reminder_id)})
        return jsonify({"message": "Reminder deleted successfully"}), 200
    except:
        return jsonify({"error": "Invalid ID"}), 400

@medicine_reminder_bp.route("/medicine-reminders/prescriptions", methods=["GET"])
def get_prescription_meds():
    user = get_user_from_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401
    
    patient_id = user.get("patiid", "PAT001")
    prescriptions_cursor = prescriptions.find({"patient_id": patient_id})
    
    formatted_meds = []
    
    for rx in prescriptions_cursor:
        doc_id = rx.get("doctor_id")
        doctor_name = "Unknown Doctor"
        if doc_id:
            doc = doctors.find_one({"doctor_id": doc_id})
            if doc:
                doctor_name = doc.get("name", doctor_name)
                
        medicines = rx.get("medicines", [])
        for med in medicines:
            formatted_meds.append({
                "id": str(uuid.uuid4()),
                "name": med.get("name", ""),
                "doctor": doctor_name,
                "dosage": med.get("dosage", ""),
                "frequency": med.get("frequency", ""),
                "duration": med.get("duration", "")
            })
            
    return jsonify(formatted_meds), 200
