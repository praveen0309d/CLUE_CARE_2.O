import os
import pytesseract
from PIL import Image
import ollama
from flask import Blueprint, request, jsonify
from datetime import datetime
import jwt
from bson import ObjectId

# Import database collections
from db.database import chatbot_messages, doctors, specialties, patients

# Set Tesseract OCR path
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

chatbot_bp = Blueprint("chatbot_bp", __name__)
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
    except Exception as e:
        print("JWT Decode Error:", e)
        return None

@chatbot_bp.route("/chat-history", methods=["GET"])
def get_chat_history():
    user = get_user_from_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401
    
    patient_id = user.get("patiid", str(user.get("_id")))
    
    # Find active chatbot document for this patient
    chat_doc = chatbot_messages.find_one({"patient_id": patient_id})
    if not chat_doc:
        return jsonify({"messages": []}), 200

    # Sort or format messages correctly
    messages = chat_doc.get("messages", [])
    
    formatted_messages = []
    for idx, msg in enumerate(messages):
        sender = msg.get("sender", "bot")
        # Map DB "patient" sender to Frontend "user" sender
        frontend_sender = "user" if sender == "patient" else "bot"
        
        # safely parse timestamp
        time_str = ""
        if isinstance(msg.get("timestamp"), datetime):
            time_str = msg.get("timestamp").strftime("%I:%M %p")
            
        formatted_messages.append({
            "id": f"msg-{idx}-{msg.get('timestamp')}",
            "text": msg.get("message", ""),
            "sender": frontend_sender,
            "time": time_str,
            "imageUrl": msg.get("image_url", "")
        })

    return jsonify({"messages": formatted_messages}), 200

@chatbot_bp.route("/chat", methods=["POST"])
def chat():
    user = get_user_from_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    patient_id = user.get("patiid", str(user.get("_id")))

    try:
        text_prompt = request.form.get("text", "")
        image_file = request.files.get("image")

        extracted_text = ""
        image_url = ""
        print("extracted_text", extracted_text)
        if image_file and image_file.filename != "":
            try:
                temp_path = "temp_chat_img.jpg"
                image_file.save(temp_path)
                
                img = Image.open(temp_path)
                extracted_text = pytesseract.image_to_string(img)
                
                # Save permanent copy
                upload_dir = os.path.join("uploads", "chat_images")
                os.makedirs(upload_dir, exist_ok=True)
                ext = image_file.filename.split('.')[-1] if '.' in image_file.filename else 'jpg'
                perm_filename = f"chat_{patient_id}_{int(datetime.utcnow().timestamp())}.{ext}"
                perm_path = os.path.join(upload_dir, perm_filename)
                
                # Make sure we convert to RGB so saving as jpeg works
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                img.save(perm_path)
                image_url = f"/uploads/chat_images/{perm_filename}"
                
                if os.path.exists(temp_path):
                    os.remove(temp_path)
            except Exception as e:
                print("❌ OCR/Image Save Error:", e)

        # 1. Look for matching Doctors / Specialties Context
        context_string = ""
        lower_prompt = text_prompt.lower()
        
        # Load all specialties from DB
        all_specs = list(specialties.find({}))
        matched_specialty_ids = []
        
        for spec in all_specs:
            spec_name = spec.get("name", "").lower()
            if spec_name and spec_name in lower_prompt:
                matched_specialty_ids.append(spec.get("_id"))
                
        if matched_specialty_ids:
            found_doctors = list(doctors.find({"specialty_id": {"$in": matched_specialty_ids}}))
            if found_doctors:
                doc_summaries = []
                for doc in found_doctors:
                    doc_summaries.append(f"{doc.get('name')} ({doc.get('experience')} years exp., {doc.get('hospital')})")
                
                context_string = "\n\n[SYSTEM CONTEXT - Known Hospital Doctors Available for Recommendation]:\n" + ", ".join(doc_summaries)

        # 2. Build final prompt for Ollama
        final_prompt = text_prompt
        if extracted_text.strip():
            final_prompt += f"\n\n[Extracted text from image attachment via OCR]:\n{extracted_text}"
            
        if context_string:
            final_prompt += context_string

        if not final_prompt.strip():
            return jsonify({"error": "Please provide a question or an image with text."}), 400

        # print(f"🤖 Sending prompt to Ollama (medbot:latest):\n{final_prompt}")

        # Send request to local Ollama instance (medbot:latest)
        response = ollama.chat(model='medbot:latest', messages=[
            {'role': 'system', 'content': 'You are a helpful hospital AI assistant. Use the provided [SYSTEM CONTEXT] (if any) to recommend specific local doctors to the user.'},
            {'role': 'user', 'content': final_prompt}
        ], keep_alive=0)
        
        bot_reply = response.get('message', {}).get('content', "Sorry, I couldn't generate a response.")
        
        # 3. Save to MongoDB
        timestamp = datetime.utcnow()
        user_message_entry = {
            "sender": "patient",
            "message": text_prompt,
            "timestamp": timestamp,
            "image_url": image_url
        }
        
        bot_message_entry = {
            "sender": "bot",
            "message": bot_reply,
            "timestamp": timestamp
        }
        
        # Upsert the chat document for this patient
        chatbot_messages.update_one(
            {"patient_id": patient_id},
            {"$push": {"messages": {"$each": [user_message_entry, bot_message_entry]}}},
            upsert=True
        )
        
        return jsonify({"response": bot_reply}), 200

    except Exception as e:
        import traceback
        traceback.print_exc()
        print("❌ Ollama Chatbot Error:", e)
        return jsonify({"error": str(e)}), 500
