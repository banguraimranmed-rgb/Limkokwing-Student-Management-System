from database import get_connection

class SettingsRepository:
    def get(self):
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute("SELECT * FROM university_settings ORDER BY id LIMIT 1")
            return cur.fetchone()

    def save(self, data):
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute("SELECT id FROM university_settings ORDER BY id LIMIT 1")
            row = cur.fetchone()
            values = (data["university_name"], data.get("logo_path"),
                      data.get("country"), data.get("address"), data.get("phone"),
                      data.get("email"), data["academic_year"], data["current_semester"])
            if row:
                cur.execute("""UPDATE university_settings SET university_name=%s,
                    logo_path=%s,country=%s,address=%s,phone=%s,email=%s,
                    academic_year=%s,current_semester=%s WHERE id=%s""",
                    values + (row["id"],))
            else:
                cur.execute("""INSERT INTO university_settings(university_name,logo_path,
                    country,address,phone,email,academic_year,current_semester)
                    VALUES(%s,%s,%s,%s,%s,%s,%s,%s)""", values)
