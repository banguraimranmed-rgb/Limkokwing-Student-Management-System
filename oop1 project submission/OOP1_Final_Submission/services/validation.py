import re
from datetime import date

def validate_person(full_name, phone=None, password=None):
    if not full_name or not full_name.strip():
        raise ValueError("Name cannot be empty.")
    if phone and not re.fullmatch(r"\d{9,15}", re.sub(r"\D", "", phone)):
        raise ValueError("Phone must contain 9–15 digits.")
    if password is not None and len(password) < 8:
        raise ValueError("Password must be at least 8 characters.")

def validate_age(age):
    if not 16 <= int(age) <= 60:
        raise ValueError("Age must be between 16 and 60.")

def validate_scores(ca, exam):
    if not 0 <= float(ca) <= 40:
        raise ValueError("Continuous assessment must be between 0 and 40.")
    if not 0 <= float(exam) <= 60:
        raise ValueError("Exam score must be between 0 and 60.")
