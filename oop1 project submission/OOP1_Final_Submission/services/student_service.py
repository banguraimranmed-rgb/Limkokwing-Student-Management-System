from repositories.student_repository import StudentRepository
from services.validation import validate_age, validate_person

class StudentService:
    def __init__(self, repository=None):
        self.repo = repository or StudentRepository()

    def save(self, data):
        validate_person(data["full_name"], data.get("guardian_phone"))
        validate_age(data["age"])
        if data.get("guardian_phone"):
            import re
            if not re.fullmatch(r"\d{9,15}", re.sub(r"\D", "", data["guardian_phone"])):
                raise ValueError("Guardian phone must contain 9–15 digits.")
        return self.repo.save(data)

    def delete(self, caller, student_pk):
        if caller.get("role") not in {"Admin", "Registrar"}:
            raise PermissionError("You do not have permission to delete student records.")
        result = self.repo.delete(student_pk)
        if caller.get("role") == "Admin":
            from database import get_connection
            with get_connection() as conn, conn.cursor() as cur:
                cur.execute("""INSERT INTO audit_log(actor_id,actor_role,action,table_name,record_id)
                    VALUES(%s,%s,'Deleted student','students',%s)""",
                    (caller["id"], caller["role"], student_pk))
        return result
