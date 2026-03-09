from flask import Blueprint, request, jsonify
from db.database import lab_reports, doctors, patients
import jwt
import os
from bson import ObjectId
from datetime import datetime

lab_report_bp = Blueprint("lab_report_bp", __name__)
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

@lab_report_bp.route("/lab-reports", methods=["GET"])
def get_lab_reports():
    user = get_user_from_token()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    patient_id = user.get("patiid", "PAT001") # Fallback to seed data patient ID

    reports = list(lab_reports.find({"patient_id": patient_id}, {"_id": 0}))

    formatted_reports = []
    
    for report in reports:
        # Get doctor name for 'uploadedBy' if possible
        doc_id = report.get("doctor_id")
        uploader_name = "System"
        if doc_id:
            doc = doctors.find_one({"doctor_id": doc_id}, {"_id": 0})
            if doc:
                uploader_name = doc.get("name", "Doctor")

        # Format Date
        uploaded_at = report.get("uploaded_at")
        date_str = "01/01/2026"
        if isinstance(uploaded_at, datetime):
            date_str = uploaded_at.strftime("%d/%m/%Y")
            
        status = report.get("status", "pending").capitalize()
        
        formatted_report = {
            "id": report.get("lab_report_id", "lr-unknown"),
            "testName": report.get("test_name", "Unknown Test"),
            "labName": report.get("lab_name", "General Lab"),
            "date": date_str,
            "status": status,
            "uploadedBy": uploader_name,
            "fileName": report.get("report_file", ""),
            "fileSize": "1.5 MB", # Mock file size
            "previewImage": "https://images.unsplash.com/photo-1579154204601-01588f351e67?q=80&w=400&auto=format&fit=crop", # Mock a valid document preview instead of the PDF link, as React Native <Image> cannot render a PDF
            "fileUrl": report.get("file_url", "")
        }
        
        formatted_reports.append(formatted_report)

    return jsonify(formatted_reports)
