from database import get_connection

class AttendanceService:
    def mark(self, student_id, course_id, attendance_date, status, marked_by):
        if status not in {"Present", "Absent", "Late"}:
            raise ValueError("Invalid attendance status.")
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute("""INSERT INTO attendance(student_id,course_id,attendance_date,status,marked_by)
                VALUES(%s,%s,%s,%s,%s)
                ON CONFLICT(student_id,course_id,attendance_date)
                DO UPDATE SET status=EXCLUDED.status, marked_by=EXCLUDED.marked_by""",
                (student_id, course_id, attendance_date, status, marked_by))

    def attendance_percentage(self, student_id, course_id):
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute("""SELECT COUNT(*) AS total,
                COUNT(*) FILTER (WHERE status IN ('Present','Late')) AS attended
                FROM attendance WHERE student_id=%s AND course_id=%s""",
                (student_id, course_id))
            row = cur.fetchone()
            return round((row["attended"] / row["total"]) * 100, 2) if row["total"] else 0.0
