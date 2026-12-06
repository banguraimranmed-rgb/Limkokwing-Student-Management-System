"""Optional demo data seed. Uses generic sample names; never overwrites existing records."""
from database import get_connection, initialize_database
from services.auth_service import AuthService

def seed():
    initialize_database()
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute("SELECT id FROM university_settings LIMIT 1")
        if not cur.fetchone():
            cur.execute("""INSERT INTO university_settings(university_name,country,academic_year,current_semester)
                VALUES('Example University','Example Country','2026/2027','Semester 1')""")
        cur.execute("SELECT id FROM people WHERE username='demo_admin'")
        if not cur.fetchone():
            cur.execute("""INSERT INTO people(full_name,username,email,password_hash,role,status)
                VALUES(%s,%s,%s,%s,'Admin','Approved')""",
                ("Demo Administrator","demo_admin","admin@example.org",
                 AuthService.hash_password("ChangeMe123!")))
        cur.execute("SELECT id FROM faculties WHERE name='Faculty of Computing'")
        faculty=cur.fetchone()
        if not faculty:
            cur.execute("INSERT INTO faculties(name) VALUES('Faculty of Computing') RETURNING id")
            faculty=cur.fetchone()
        cur.execute("SELECT id FROM departments WHERE name='Computing' AND faculty_id=%s",(faculty["id"],))
        dep=cur.fetchone()
        if not dep:
            cur.execute("INSERT INTO departments(name,faculty_id) VALUES('Computing',%s) RETURNING id",(faculty["id"],))
            dep=cur.fetchone()
        cur.execute("SELECT id FROM programmes WHERE name='BSc Computer Science' AND department_id=%s",(dep["id"],))
        if not cur.fetchone():
            cur.execute("""INSERT INTO programmes(name,department_id,duration_years,fee_per_semester)
                VALUES('BSc Computer Science',%s,4,1500)""",(dep["id"],))
    print("Demo seed ready. Login: demo_admin / ChangeMe123! — change this password immediately.")

if __name__=="__main__": seed()
