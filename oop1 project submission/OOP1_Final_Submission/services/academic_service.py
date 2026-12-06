from database import get_connection
from repositories.academic_repository import AcademicRepository
from services.grade_service import GradeService
from services.attendance_service import AttendanceService

class AcademicService:
    def __init__(self, repo=None):
        self.repo=repo or AcademicRepository()
        self.attendance=AttendanceService()

    @staticmethod
    def require_role(caller, roles):
        if caller.get("role") not in roles or caller.get("status")!="Approved":
            raise PermissionError("Your account does not have permission for this action.")

    def save_grade(self, caller, student_id, course_id, ca, exam, year, semester):
        self.require_role(caller, {"Admin", "Registrar", "Lecturer"})

        if caller["role"] == "Lecturer":
            course_ids = {c["id"] for c in self.repo.list_courses(caller["id"])}
            if course_id not in course_ids:
                raise PermissionError("Lecturers can grade only their assigned courses.")

        with get_connection() as conn, conn.cursor() as cur:
            cur.execute(
                """SELECT 1 FROM enrollments
                WHERE student_id=%s AND course_id=%s
                AND academic_year=%s AND semester=%s""",
                (student_id, course_id, year, semester)
            )

            if not cur.fetchone():
                raise ValueError(
                    "The student is not enrolled in this course for the selected academic period."
                )

        meta = GradeService.calculate(ca, exam)
        meta.update(
            academic_year=year,
            semester=semester,
            entered_by=caller["id"]
        )

        grade_id = self.repo.save_grade(student_id, course_id, ca, exam, meta)

        with get_connection() as conn, conn.cursor() as cur:
            cur.execute(
                "SELECT person_id FROM students WHERE id=%s",
                (student_id,)
            )
            student = cur.fetchone()

            cur.execute(
                "SELECT AVG(grade_point) AS gpa FROM grades WHERE student_id=%s",
                (student_id,)
            )
            gpa = cur.fetchone()["gpa"]

            if student and student["person_id"] and gpa is not None and float(gpa) < 2.0:
                cur.execute(
                    """INSERT INTO notifications(user_id, message, type)
                    VALUES(%s, %s, 'at_risk')""",
                    (
                        student["person_id"],
                        f"Academic support alert: your current GPA is {float(gpa):.2f}. Please contact your academic adviser."
                    )
                )

        return grade_id

    def mark_attendance(self, caller, student_id, course_id, day, status):
        self.require_role(caller, {"Admin","Registrar","Lecturer"})
        if caller["role"]=="Lecturer":
            course_ids={c["id"] for c in self.repo.list_courses(caller["id"])}
            if course_id not in course_ids: raise PermissionError("Lecturers can mark attendance only for their assigned courses.")
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute("SELECT 1 FROM enrollments WHERE student_id=%s AND course_id=%s",(student_id,course_id))
            if not cur.fetchone(): raise ValueError("The student is not enrolled in this course.")
        return self.attendance.mark(student_id,course_id,day,status,caller["id"])
