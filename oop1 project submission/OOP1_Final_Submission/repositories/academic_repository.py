from database import get_connection

class AcademicRepository:
    def list_faculties(self):
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute("SELECT f.*, p.full_name AS dean_name FROM faculties f LEFT JOIN people p ON p.id=f.dean_id ORDER BY f.name")
            return cur.fetchall()

    def save_faculty(self, name, dean_id=None, record_id=None):
        with get_connection() as conn, conn.cursor() as cur:
            if record_id:
                cur.execute("UPDATE faculties SET name=%s,dean_id=%s WHERE id=%s RETURNING id",(name,dean_id,record_id))
            else:
                cur.execute("INSERT INTO faculties(name,dean_id) VALUES(%s,%s) RETURNING id",(name,dean_id))
            return cur.fetchone()["id"]

    def list_departments(self):
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute("""SELECT d.*, f.name AS faculty_name FROM departments d
                           JOIN faculties f ON f.id=d.faculty_id ORDER BY f.name,d.name""")
            return cur.fetchall()

    def save_department(self, name, faculty_id, hod_id=None, record_id=None):
        with get_connection() as conn, conn.cursor() as cur:
            if record_id:
                cur.execute("UPDATE departments SET name=%s,faculty_id=%s,hod_id=%s WHERE id=%s RETURNING id",
                            (name,faculty_id,hod_id,record_id))
            else:
                cur.execute("INSERT INTO departments(name,faculty_id,hod_id) VALUES(%s,%s,%s) RETURNING id",
                            (name,faculty_id,hod_id))
            return cur.fetchone()["id"]

    def list_programmes(self):
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute("""SELECT p.*,d.name AS department_name FROM programmes p
                           JOIN departments d ON d.id=p.department_id ORDER BY p.name""")
            return cur.fetchall()

    def save_programme(self, name, department_id, duration_years, fee_per_semester, record_id=None):
        with get_connection() as conn, conn.cursor() as cur:
            if record_id:
                cur.execute("""UPDATE programmes SET name=%s,department_id=%s,duration_years=%s,
                               fee_per_semester=%s WHERE id=%s RETURNING id""",
                            (name,department_id,duration_years,fee_per_semester,record_id))
            else:
                cur.execute("""INSERT INTO programmes(name,department_id,duration_years,fee_per_semester)
                               VALUES(%s,%s,%s,%s) RETURNING id""",
                            (name,department_id,duration_years,fee_per_semester))
            return cur.fetchone()["id"]

    def list_courses(self, lecturer_id=None):
        with get_connection() as conn, conn.cursor() as cur:
            if lecturer_id:
                cur.execute("""SELECT c.*,p.name AS programme_name,pe.full_name AS lecturer_name
                    FROM courses c JOIN programmes p ON p.id=c.programme_id
                    LEFT JOIN people pe ON pe.id=c.lecturer_id
                    WHERE c.lecturer_id=%s ORDER BY c.course_code""",(lecturer_id,))
            else:
                cur.execute("""SELECT c.*,p.name AS programme_name,pe.full_name AS lecturer_name
                    FROM courses c JOIN programmes p ON p.id=c.programme_id
                    LEFT JOIN people pe ON pe.id=c.lecturer_id ORDER BY c.course_code""")
            return cur.fetchall()

    def save_course(self, code, title, credits, programme_id, semester, lecturer_id=None, record_id=None):
        with get_connection() as conn, conn.cursor() as cur:
            if record_id:
                cur.execute("""UPDATE courses SET course_code=%s,title=%s,credit_hours=%s,
                    programme_id=%s,semester=%s,lecturer_id=%s WHERE id=%s RETURNING id""",
                    (code,title,credits,programme_id,semester,lecturer_id,record_id))
            else:
                cur.execute("""INSERT INTO courses(course_code,title,credit_hours,programme_id,semester,lecturer_id)
                    VALUES(%s,%s,%s,%s,%s,%s) RETURNING id""",
                    (code,title,credits,programme_id,semester,lecturer_id))
            return cur.fetchone()["id"]

    def delete(self, table, record_id):
        allowed={"faculties","departments","programmes","courses"}
        if table not in allowed:
            raise ValueError("Unsupported academic record type.")
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute(f"DELETE FROM {table} WHERE id=%s",(record_id,))
            return cur.rowcount

    def list_people(self, role=None):
        with get_connection() as conn, conn.cursor() as cur:
            if role:
                cur.execute("SELECT id,full_name FROM people WHERE role=%s AND status='Approved' ORDER BY full_name",(role,))
            else:
                cur.execute("SELECT id,full_name FROM people WHERE status='Approved' ORDER BY full_name")
            return cur.fetchall()

    def list_enrollments(self):
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute("""
                SELECT
                    e.id,
                    e.student_id AS student_pk,
                    e.course_id AS course_pk,
                    s.student_id,
                    s.full_name,
                    c.course_code,
                    c.title,
                    e.academic_year,
                    e.semester
                FROM enrollments e
                JOIN students s ON s.id=e.student_id
                JOIN courses c ON c.id=e.course_id
                ORDER BY e.id DESC
            """)
            return cur.fetchall()

    def enroll(self, student_id, course_id, year, semester):
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute(
                "CALL sp_enroll_student(%s, %s, %s, %s, NULL)",
                (student_id, course_id, year, semester),
            )
            result = cur.fetchone()
            return result["p_enrollment_id"] if result else None

    def update_enrollment(self, student_id, course_id, year, semester, record_id):
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute("""
                UPDATE enrollments
                SET student_id=%s, course_id=%s,
                    academic_year=%s, semester=%s
                WHERE id=%s
                RETURNING id
            """, (student_id, course_id, year, semester, record_id))
            row = cur.fetchone()
            return row["id"] if row else None

    def delete_enrollment(self, record_id):
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute(
                "DELETE FROM enrollments WHERE id=%s",
                (record_id,)
            )
            return cur.rowcount

    def list_students(self):
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute("SELECT id,student_id,full_name FROM students ORDER BY full_name")
            return cur.fetchall()

    def list_attendance(self, course_id=None, on_date=None):
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute("""SELECT a.*,s.student_id,s.full_name,c.course_code
                FROM attendance a JOIN students s ON s.id=a.student_id
                JOIN courses c ON c.id=a.course_id
                WHERE (%s IS NULL OR a.course_id=%s) AND (%s IS NULL OR a.attendance_date=%s)
                ORDER BY a.attendance_date DESC,s.full_name""",(course_id,course_id,on_date,on_date))
            return cur.fetchall()

    def list_grades(self):
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute("""SELECT g.*,s.student_id,s.full_name,c.course_code
                FROM grades g JOIN students s ON s.id=g.student_id
                JOIN courses c ON c.id=g.course_id ORDER BY g.academic_year DESC,g.semester""")
            return cur.fetchall()

    def save_grade(self, student_id, course_id, ca, exam, meta):
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute("""INSERT INTO grades(
                student_id, course_id, continuous_assessment, exam_score,
                grade_letter, grade_point, remark, academic_year, semester, entered_by
            )
            VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            ON CONFLICT(student_id, course_id, academic_year, semester)
            DO UPDATE SET
                continuous_assessment = EXCLUDED.continuous_assessment,
                exam_score = EXCLUDED.exam_score,
                grade_letter = EXCLUDED.grade_letter,
                grade_point = EXCLUDED.grade_point,
                remark = EXCLUDED.remark,
                entered_by = EXCLUDED.entered_by
            RETURNING id""",
                        (
                            student_id, course_id, ca, exam,
                            meta["grade_letter"], meta["grade_point"],
                            meta["remark"], meta["academic_year"],
                            meta["semester"], meta["entered_by"]
                        ))
            return cur.fetchone()["id"]

    def dashboard_stats(self):
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute("""SELECT
                (SELECT COUNT(*) FROM students) AS students,
                (SELECT COUNT(*) FROM people WHERE role='Lecturer' AND status='Approved') AS lecturers,
                (SELECT COUNT(*) FROM courses) AS courses,
                (SELECT COUNT(*) FROM attendance WHERE attendance_date=CURRENT_DATE) AS attendance_today,
                (SELECT COALESCE(SUM(amount),0) FROM payments) AS fees_collected""")
            return cur.fetchone()

    def at_risk_students(self):
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute("""SELECT s.student_id,s.full_name,ROUND(AVG(g.grade_point),2) AS gpa
                FROM students s JOIN grades g ON g.student_id=s.id
                GROUP BY s.id,s.student_id,s.full_name
                HAVING AVG(g.grade_point)<2.0 ORDER BY AVG(g.grade_point)""")
            return cur.fetchall()

    def audit_entries(self):
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute("""SELECT a.*,p.full_name FROM audit_log a
                LEFT JOIN people p ON p.id=a.actor_id ORDER BY a.created_at DESC LIMIT 500""")
            return cur.fetchall()

    def student_transcript(self, student_pk):
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute("""SELECT s.student_id,s.full_name,p.name AS programme_name,
                c.course_code,c.title,c.credit_hours,g.academic_year,g.semester,
                g.continuous_assessment,g.exam_score,g.total_score,g.grade_letter,g.grade_point,g.remark
                FROM students s JOIN programmes p ON p.id=s.programme_id
                LEFT JOIN grades g ON g.student_id=s.id
                LEFT JOIN courses c ON c.id=g.course_id
                WHERE s.id=%s ORDER BY g.academic_year,g.semester,c.course_code""",(student_pk,))
            return cur.fetchall()

    def get_programme_department_id(self, record_id):
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute(
                "SELECT department_id FROM programmes WHERE id = %s",
                (record_id,)
            )
            row = cur.fetchone()
            return row["department_id"] if row else None
