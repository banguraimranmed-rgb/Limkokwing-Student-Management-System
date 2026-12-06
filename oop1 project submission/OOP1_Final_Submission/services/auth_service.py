import bcrypt
from repositories.people_repository import PeopleRepository
from services.validation import validate_person

class AuthService:
    def __init__(self, people_repo=None):
        self.people = people_repo or PeopleRepository()

    @staticmethod
    def hash_password(password):
        return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    @staticmethod
    def verify_password(password, password_hash):
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))

    def register(self, full_name, username, email, phone, password, confirm_password):
        validate_person(full_name, phone, password)
        if password != confirm_password:
            raise ValueError("Passwords do not match.")
        if not username.strip() or not email.strip():
            raise ValueError("Username and email are required.")
        return self.people.save({
            "full_name": full_name.strip(), "username": username.strip(),
            "email": email.strip().lower(), "phone": phone.strip(),
            "password_hash": self.hash_password(password)
        })

    def login(self, username, password):
        person = self.people.get_by_username(username.strip())
        if not person:
            raise ValueError("Invalid username or password.")
        if person["status"] == "Pending_Role":
            raise PermissionError("Waiting for Admin approval.")
        if person["status"] != "Approved" or not person["role"]:
            raise PermissionError("This account is not approved for login.")
        if not self.verify_password(password, person["password_hash"]):
            raise ValueError("Invalid username or password.")
        return person
