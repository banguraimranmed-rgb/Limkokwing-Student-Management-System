from repositories.base_repository import BaseRepository
from database import get_connection

class StudentRepository(BaseRepository):
    def save(self, data):
        with get_connection() as conn, conn.cursor() as cur:
            if data.get("id"):
                cur.execute("""UPDATE students SET full_name=%s, gender=%s,
                    date_of_birth=%s, age=%s, programme_id=%s, level=%s,
                    guardian_name=%s, guardian_phone=%s, address=%s, person_id=%s
                    WHERE id=%s RETURNING id""",
                    (data["full_name"], data["gender"], data["date_of_birth"],
                     data["age"], data["programme_id"], data["level"],
                     data.get("guardian_name"), data.get("guardian_phone"),
                     data.get("address"), data.get("person_id"), data["id"]))
                row = cur.fetchone()
                return row["id"] if row else None
            cur.execute("""INSERT INTO students(student_id,full_name,gender,date_of_birth,
                age,programme_id,level,guardian_name,guardian_phone,address,created_by,person_id)
                VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING id""",
                (data["student_id"], data["full_name"], data["gender"],
                 data["date_of_birth"], data["age"], data["programme_id"],
                 data["level"], data.get("guardian_name"), data.get("guardian_phone"),
                 data.get("address"), data.get("created_by"), data.get("person_id")))
            return cur.fetchone()["id"]

    def get_all(self):
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute("""SELECT s.*, p.name AS programme_name
                FROM students s JOIN programmes p ON p.id=s.programme_id
                ORDER BY s.full_name""")
            return cur.fetchall()

    def search(self, term="", programme_id=None, level=None):
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute("""SELECT s.*, p.name AS programme_name
                FROM students s JOIN programmes p ON p.id=s.programme_id
                WHERE (%s='' OR s.full_name ILIKE %s OR s.student_id ILIKE %s
                       OR p.name ILIKE %s)
                  AND (%s IS NULL OR s.programme_id=%s)
                  AND (%s IS NULL OR s.level=%s)
                ORDER BY s.full_name""",
                (term, f"%{term}%", f"%{term}%", f"%{term}%",
                 programme_id, programme_id, level, level))
            return cur.fetchall()

    def delete(self, record_id):
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute("DELETE FROM students WHERE id=%s", (record_id,))
            return cur.rowcount

    def next_student_id(self, year):
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute("""SELECT COUNT(*) AS n FROM students
                           WHERE student_id LIKE %s""", (f"UNI-{year}-%",))
            return f"UNI-{year}-{cur.fetchone()['n'] + 1:04d}"
