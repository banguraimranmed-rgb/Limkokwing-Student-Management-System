from repositories.base_repository import BaseRepository
from database import get_connection

class PeopleRepository(BaseRepository):
    def save(self, data):
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute("""INSERT INTO people
                (full_name, username, email, phone, password_hash, role, status)
                VALUES (%s,%s,%s,%s,%s,NULL,'Pending_Role') RETURNING id""",
                (data["full_name"], data["username"], data["email"],
                 data.get("phone"), data["password_hash"]))
            return cur.fetchone()["id"]

    def get_all(self):
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute("""SELECT id, full_name, username, email, phone, role, status,
                                  assigned_department, assigned_course, created_at
                           FROM people ORDER BY created_at DESC""")
            return cur.fetchall()

    def get_pending(self):
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute("""SELECT id, full_name, username, email, phone, created_at
                           FROM people WHERE status='Pending_Role'
                           ORDER BY created_at""")
            return cur.fetchall()

    def get_by_username(self, username):
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute("SELECT * FROM people WHERE username = %s", (username,))
            return cur.fetchone()

    def assign_role(self, person_id, role, department_id, course_id, admin_id):
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute("""UPDATE people SET role=%s, assigned_department=%s,
                           assigned_course=%s, assigned_by=%s, status='Approved'
                           WHERE id=%s RETURNING id""",
                        (role, department_id, course_id, admin_id, person_id))
            return cur.fetchone()

    def set_status(self, person_id, status):
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute("UPDATE people SET status=%s WHERE id=%s RETURNING id",
                        (status, person_id))
            return cur.fetchone()

    def create_admin(self, data, actor_id):
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute("""INSERT INTO people(full_name,username,email,phone,password_hash,
                           role,status,assigned_by)
                           VALUES(%s,%s,%s,%s,%s,'Admin','Approved',%s) RETURNING id""",
                        (data["full_name"], data["username"], data["email"],
                         data.get("phone"), data["password_hash"], actor_id))
            return cur.fetchone()["id"]

    def delete(self, record_id):
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute("DELETE FROM people WHERE id=%s", (record_id,))
            return cur.rowcount
