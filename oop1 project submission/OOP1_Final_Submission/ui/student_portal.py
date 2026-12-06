from PyQt6.QtWidgets import QWidget,QVBoxLayout,QLabel,QTableWidget,QTableWidgetItem,QMessageBox
from ui.base_window import BaseWindow
from database import get_connection

class StudentPortal(BaseWindow):
    def __init__(self, person, university_name, on_logout=None):
        super().__init__(university_name); self.person=person
        w=QWidget(); l=QVBoxLayout(w)
        header=QLabel(f"My Academic Record — {person.get('full_name', 'Student')}")
        l.addWidget(header)
        if callable(on_logout):
            from PyQt6.QtWidgets import QPushButton
            logout=QPushButton("Logout")
            logout.clicked.connect(on_logout)
            l.addWidget(logout)
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute("SELECT * FROM students WHERE person_id=%s",(person["id"],)); student=cur.fetchone()
            if not student:
                l.addWidget(QLabel("Your student profile has not yet been linked by the Registrar."))
            else:
                l.addWidget(QLabel(f"Student ID: {student['student_id']}  |  Name: {student['full_name']}  |  Age: {student['age']}"))
                cur.execute("""SELECT c.course_code,c.title,e.academic_year,e.semester FROM enrollments e
                    JOIN courses c ON c.id=e.course_id WHERE e.student_id=%s ORDER BY e.academic_year DESC""",(student["id"],))
                courses=cur.fetchall(); l.addWidget(QLabel("My Courses"))
                t=QTableWidget(len(courses),4); t.setHorizontalHeaderLabels(["Code","Course","Year","Semester"])
                for i,r in enumerate(courses):
                    for j,k in enumerate(["course_code","title","academic_year","semester"]): t.setItem(i,j,QTableWidgetItem(str(r[k])))
                l.addWidget(t)
                cur.execute("""SELECT c.course_code,g.academic_year,g.semester,g.total_score,g.grade_letter,g.grade_point
                    FROM grades g JOIN courses c ON c.id=g.course_id WHERE g.student_id=%s""",(student["id"],))
                grades=cur.fetchall(); l.addWidget(QLabel("My Grades"))
                gt=QTableWidget(len(grades),6); gt.setHorizontalHeaderLabels(["Course","Year","Semester","Total","Grade","Point"])
                for i,r in enumerate(grades):
                    for j,k in enumerate(["course_code","academic_year","semester","total_score","grade_letter","grade_point"]): gt.setItem(i,j,QTableWidgetItem(str(r[k])))
                l.addWidget(gt)
                cur.execute("SELECT amount_due,amount_paid,balance,status,academic_year,semester FROM fees WHERE student_id=%s",(student["id"],))
                fees=cur.fetchall(); l.addWidget(QLabel("My Fees"))
                ft=QTableWidget(len(fees),6); ft.setHorizontalHeaderLabels(["Due","Paid","Balance","Status","Year","Semester"])
                for i,r in enumerate(fees):
                    for j,k in enumerate(["amount_due","amount_paid","balance","status","academic_year","semester"]): ft.setItem(i,j,QTableWidgetItem(str(r[k])))
                l.addWidget(ft)
        self.setCentralWidget(w)
