from flask import Flask
from flask_cors import CORS
from flask import send_from_directory

from blueprints.login import login_bp
from blueprints.patient.profile_routes import profile_bp
from blueprints.patient.appointment_routes import appointment_bp
from blueprints.patient.prescription_routes import prescription_bp
from blueprints.patient.lab_report_routes import lab_report_bp
from blueprints.patient.medicine_reminder_routes import medicine_reminder_bp
from blueprints.patient.doctor_message_routes import doctor_message_bp
from services.diseaseai import disease_bp
from services.chatbotai import chatbot_bp

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = "uploads"


@app.route("/")
def home():
    return "He is flying"

@app.route("/uploads/<path:filename>")
def uploaded_files(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)

# Register Blueprints
app.register_blueprint(login_bp, url_prefix="/api/auth")
app.register_blueprint(profile_bp, url_prefix="/api/patient")
app.register_blueprint(appointment_bp, url_prefix="/api/patient")
app.register_blueprint(prescription_bp, url_prefix="/api/patient")
app.register_blueprint(lab_report_bp, url_prefix="/api/patient")
app.register_blueprint(medicine_reminder_bp, url_prefix="/api/patient")
app.register_blueprint(doctor_message_bp, url_prefix="/api/patient")
app.register_blueprint(disease_bp, url_prefix="/api/patient")
app.register_blueprint(chatbot_bp, url_prefix="/api/patient")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)