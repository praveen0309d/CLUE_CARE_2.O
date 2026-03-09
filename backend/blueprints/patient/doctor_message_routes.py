from flask import Blueprint, request, jsonify
from db.database import doctor_messages, doctors, specialties, patients
import jwt
import os
from bson import ObjectId
from datetime import datetime
import uuid

doctor_message_bp = Blueprint("doctor_message_bp", __name__)
SECRET_KEY = os.getenv("SECRET_KEY", "cluecare_secret")
UPLOAD_FOLDER = os.path.join("uploads", "doctor_chat")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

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

@doctor_message_bp.route("/doctor-messages/specialties", methods=["GET"])
def get_specialties():
    data = list(specialties.find({}, {"name": 1, "icon": 1}))
    colors = ["#EF4444", "#8B5CF6", "#F59E0B", "#EC4899", "#10B981", "#3B82F6", "#0EA5E9"]
    formatted = []
    for idx, spec in enumerate(data):
        formatted.append({
            "id": str(spec["_id"]),
            "name": spec.get("name", "Unknown"),
            "icon": spec.get("icon", "medical-outline"),
            "color": colors[idx % len(colors)]
        })
    return jsonify(formatted)

@doctor_message_bp.route("/doctor-messages/doctors/<specialty_id>", methods=["GET"])
def get_doctors_by_specialty(specialty_id):
    doctor_list = list(doctors.find({"specialty_id": specialty_id}, {"_id": 0, "password": 0}))
    formatted = []
    for doc in doctor_list:
        spec_doc = specialties.find_one({"_id": doc.get("specialty_id")})
        doc_spec_name = spec_doc.get("name") if spec_doc else ""
        formatted.append({
            "id": doc.get("doctor_id"),
            "name": doc.get("name"),
            "specialty": doc_spec_name,
            "experience": f"{doc.get('experience', 0)} Years exp.",
            "isOnline": doc.get("status") == "online",
            "image": doc.get("profile_image", "https://i.pravatar.cc/150")
        })
    return jsonify(formatted)

@doctor_message_bp.route("/doctor-messages/chat/<doctor_id>", methods=["GET"])
def get_chat_history(doctor_id):
    user = get_user_from_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401
        
    patient_id = user.get("patiid", str(user.get("_id")))
    
    chat_doc = doctor_messages.find_one({
        "patient_id": patient_id,
        "doctor_id": doctor_id
    })
    
    if not chat_doc:
        return jsonify({"messages": []}), 200

    messages = chat_doc.get("messages", [])
    formatted_messages = []
    
    for idx, msg in enumerate(messages):
        time_str = ""
        if isinstance(msg.get("timestamp"), datetime):
            time_str = msg.get("timestamp").strftime("%I:%M %p")
            
        formatted_messages.append({
            "id": f"msg-{idx}-{msg.get('timestamp')}",
            "text": msg.get("content", ""),
            "sender": msg.get("sender"), # "patient" or "doctor"
            "time": time_str,
            "type": msg.get("type", "text"),
            "attachmentName": msg.get("attachment_name")
        })

    return jsonify({"messages": formatted_messages}), 200

@doctor_message_bp.route("/doctor-messages/chat/<doctor_id>", methods=["POST"])
def send_message(doctor_id):
    user = get_user_from_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    patient_id = user.get("patiid", str(user.get("_id")))
    content = request.form.get("text", "")
    attached_file = request.files.get("file")
    msg_type = "text"
    attachment_name = None
    
    if attached_file and attached_file.filename != "":
        # Process file
        ext = attached_file.filename.split('.')[-1] if '.' in attached_file.filename else 'jpg'
        attachment_name = attached_file.filename
        
        # Determine msg type crudely
        if ext.lower() in ['jpg', 'jpeg', 'png', 'gif']:
            msg_type = "image"
        elif ext.lower() in ['m4a', 'mp3', 'wav']:
            msg_type = "audio"
        else:
            msg_type = "file"
            
        perm_filename = f"chat_{patient_id}_{doctor_id}_{int(datetime.utcnow().timestamp())}.{ext}"
        perm_path = os.path.join(UPLOAD_FOLDER, perm_filename)
        attached_file.save(perm_path)
        content = f"/uploads/doctor_chat/{perm_filename}" # We store the url in content if it's a file
    
    timestamp = datetime.utcnow()
    new_message = {
        "sender": "patient",
        "type": msg_type,
        "content": content,
        "timestamp": timestamp,
        "attachment_name": attachment_name
    }
    
    # Upsert the chat document
    chat_room_id = f"CHAT_{patient_id}_{doctor_id}"
    doctor_messages.update_one(
        {"patient_id": patient_id, "doctor_id": doctor_id},
        {
            "$set": {"chat_room_id": chat_room_id},
            "$push": {"messages": new_message}
        },
        upsert=True
    )
    
    return jsonify({"message": "Sent successfully"}), 200
