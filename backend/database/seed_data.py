from pymongo import MongoClient
from datetime import datetime

# MongoDB connection
client = MongoClient("mongodb://localhost:27017/")
db = client["CLUECARE"]

# Collections
doctors = db["doctors"]
specialties = db["specialties"]
appointments = db["appointments"]
prescriptions = db["prescriptions"]
lab_reports = db["lab_reports"]
medicine_reminders = db["medicine_reminders"]
disease_predictions = db["disease_predictions"]
chatbot_messages = db["chatbot_messages"]
doctor_messages = db["doctor_messages"]

# -------------------------------
# Doctors Collection
# -------------------------------
doctor_data = {
    "name": "Dr. Kumar",
    "doctor_id": "DOC001",
    "email": "kumar@hospital.com",
    "phone": "+91 9988776655",
    "specialty_id": "cardiology_id",
    "experience": 10,
    "hospital": "City Medical Center",
    "profile_image": "doctor1.jpg",
    "status": "online",
    "created_at": datetime.utcnow()
}

doctors.insert_one(doctor_data)

# -------------------------------
# Specialties Collection
# -------------------------------
specialty_data = {
    "_id": "cardiology_id",
    "name": "Cardiology",
    "icon": "heart_icon"
}

specialties.insert_one(specialty_data)

# -------------------------------
# Appointments Collection
# -------------------------------
appointment_data = {
    "appointment_id": "APT001",
    "patient_id": "PAT001",
    "doctor_id": "DOC001",
    "specialty_id": "cardiology_id",
    "appointment_date": "2026-03-12",
    "appointment_time": "10:30 AM",
    "hospital": "City Medical Center",
    "status": "scheduled",
    "created_at": datetime.utcnow()
}

appointments.insert_one(appointment_data)

# -------------------------------
# Prescriptions Collection
# -------------------------------
prescription_data = {
    "prescription_id": "PRE001",
    "patient_id": "PAT001",
    "doctor_id": "DOC001",
    "appointment_id": "APT001",
    "diagnosis": "Mild Fever",
    "medicines": [
        {
            "name": "Paracetamol",
            "dosage": "500mg",
            "frequency": "Twice daily",
            "duration": "3 days"
        },
        {
            "name": "Vitamin C",
            "dosage": "1 tablet",
            "frequency": "Once daily",
            "duration": "5 days"
        }
    ],
    "doctor_notes": "Drink plenty of water",
    "created_at": datetime.utcnow()
}

prescriptions.insert_one(prescription_data)

# -------------------------------
# Lab Reports Collection
# -------------------------------
lab_report_data = {
    "lab_report_id": "LAB001",
    "patient_id": "PAT001",
    "doctor_id": "DOC001",
    "test_name": "Blood Test",
    "lab_name": "City Diagnostic Center",
    "report_file": "blood_report.pdf",
    "file_url": "/uploads/reports/blood_report.pdf",
    "status": "completed",
    "uploaded_at": datetime.utcnow()
}

lab_reports.insert_one(lab_report_data)

# -------------------------------
# Medicine Reminder Collection
# -------------------------------
reminder_data = {
    "reminder_id": "REM001",
    "patient_id": "PAT001",
    "medicine_name": "Paracetamol",
    "dosage": "500mg",
    "times": ["08:00", "14:00", "20:00"],
    "start_date": "2026-03-10",
    "end_date": "2026-03-13",
    "created_at": datetime.utcnow()
}

medicine_reminders.insert_one(reminder_data)

# -------------------------------
# Disease Prediction Collection
# -------------------------------
prediction_data = {
    "prediction_id": "PRED001",
    "patient_id": "PAT001",
    "image_url": "/uploads/disease_images/skin1.jpg",
    "predicted_disease": "Skin Allergy",
    "confidence": 0.87,
    "description": "Possible skin irritation",
    "created_at": datetime.utcnow()
}

disease_predictions.insert_one(prediction_data)

# -------------------------------
# Chatbot Messages Collection
# -------------------------------
chatbot_data = {
    "chat_id": "CHATBOT001",
    "patient_id": "PAT001",
    "messages": [
        {
            "sender": "patient",
            "message": "I have headache",
            "timestamp": datetime.utcnow()
        },
        {
            "sender": "bot",
            "message": "Drink water and rest",
            "timestamp": datetime.utcnow()
        }
    ]
}

chatbot_messages.insert_one(chatbot_data)

# -------------------------------
# Doctor Messages Collection
# -------------------------------
doctor_chat_data = {
    "chat_room_id": "CHAT001",
    "patient_id": "PAT001",
    "doctor_id": "DOC001",
    "messages": [
        {
            "sender": "patient",
            "type": "text",
            "content": "Doctor I have chest pain",
            "timestamp": datetime.utcnow()
        },
        {
            "sender": "doctor",
            "type": "text",
            "content": "Please explain the symptoms",
            "timestamp": datetime.utcnow()
        },
        {
            "sender": "patient",
            "type": "image",
            "content": "uploads/report.jpg",
            "timestamp": datetime.utcnow()
        }
    ]
}

doctor_messages.insert_one(doctor_chat_data)

print("✅ Sample data inserted successfully into MongoDB!")