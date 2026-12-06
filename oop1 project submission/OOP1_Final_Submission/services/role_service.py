from repositories.people_repository import PeopleRepository
from database import get_connection

VALID_ROLES = {"Admin", "Lecturer", "Student", "Registrar"}

class RoleService:
    def __init__(self, people_repo=None):
        self.people = people_repo or PeopleRepository()

    @staticmethod
    def _require_admin(caller):
        if not caller or caller.get("role") != "Admin" or caller.get("status") != "Approved":
            raise PermissionError("Only an approved Admin can perform this action.")

    def _audit(self, caller, action, table_name, record_id):
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute("""INSERT INTO audit_log(actor_id,actor_role,action,table_name,record_id)
                           VALUES(%s,%s,%s,%s,%s)""",
                        (caller["id"], caller["role"], action, table_name, record_id))

    def assign_role(self, caller, person_id, role, department_id=None, course_id=None):
        self._require_admin(caller)
        if role not in VALID_ROLES:
            raise ValueError("Choose a valid role.")
        row = self.people.assign_role(person_id, role, department_id, course_id, caller["id"])
        self._audit(caller, f"Assigned role {role} and approved person", "people", person_id)
        if row and role == "Lecturer":
            with get_connection() as conn, conn.cursor() as cur:
                cur.execute("""INSERT INTO notifications(user_id,message,type)
                    VALUES(%s,%s,'account_approved')""",
                    (person_id, "Your Lecturer account has been approved. You can now sign in."))
        return row

    def approve_or_reject(self, caller, person_id, status):
        self._require_admin(caller)
        if status not in {"Approved", "Rejected"}:
            raise ValueError("Status must be Approved or Rejected.")
        row = self.people.set_status(person_id, status)
        self._audit(caller, f"{status} person", "people", person_id)
        return row

    def create_admin(self, caller, data):
        self._require_admin(caller)
        from services.auth_service import AuthService
        from services.validation import validate_person
        validate_person(data["full_name"], data.get("phone"), data["password"])
        data = dict(data)
        data["password_hash"] = AuthService.hash_password(data.pop("password"))
        new_id = self.people.create_admin(data, caller["id"])
        self._audit(caller, "Created Admin account", "people", new_id)
        return new_id
