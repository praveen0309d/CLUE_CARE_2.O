import os
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")

client = MongoClient(MONGO_URI)
db = client["CLUECARE"]

patients = db["patients"]
doctors = db["doctors"]
nurses = db["nurses"]
admins = db["admins"]

# Added collections
appointments = db["appointments"]
chatbot_messages = db["chatbot_messages"]
disease_predictions = db["disease_predictions"]
doctor_messages = db["doctor_messages"]
lab_reports = db["lab_reports"]
medicine_reminders = db["medicine_reminders"]
prescriptions = db["prescriptions"]
specialties = db["specialties"]