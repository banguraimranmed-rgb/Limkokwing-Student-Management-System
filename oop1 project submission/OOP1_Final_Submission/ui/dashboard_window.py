from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QFrame,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QMessageBox
)

from PyQt6.QtGui import QPixmap

from ui.base_window import BaseWindow
from repositories.student_repository import StudentRepository
from repositories.academic_repository import AcademicRepository

class DashboardWindow(BaseWindow):
    def __init__(self, person, on_logout):
        self.person=person; self.on_logout=on_logout
        from repositories.settings_repository import SettingsRepository
        settings=SettingsRepository().get()
        super().__init__(settings["university_name"] if settings else "University")
        self.settings=settings
        root=QWidget(); outer=QHBoxLayout(root); outer.setContentsMargins(0,0,0,0)
        side=QFrame(); side.setObjectName("Sidebar"); side.setFixedWidth(225); sl=QVBoxLayout(side)
        brand=QLabel(self.university_name); brand.setObjectName("Brand"); sl.addWidget(brand)
        if settings and settings.get("logo_path"):
            logo=QLabel(); pix=QPixmap(settings["logo_path"])
            if not pix.isNull(): logo.setPixmap(pix.scaledToWidth(150))
            sl.addWidget(logo)
        role = person.get("role")
        if role == "Admin":
            nav = ["Dashboard", "Students", "Courses", "Enrollments", "Attendance",
                   "Grades", "Fees", "Reports", "Manage Users", "University Settings",
                   "Audit Log", "Academic Structure"]
        elif role == "Registrar":
            nav = ["Dashboard", "Students", "Courses", "Enrollments", "Attendance",
                   "Grades", "Fees", "Reports", "Academic Structure"]
        elif role == "Lecturer":
            nav = ["Dashboard", "Courses", "Attendance", "Grades", "Reports"]
        else:
            nav = ["Dashboard", "Reports"]
        for item in nav:
            b=QPushButton(item); b.setObjectName("NavButton"); b.clicked.connect(lambda _,n=item:self.navigate(n)); sl.addWidget(b)
        sl.addStretch(); logout=QPushButton("Logout"); logout.clicked.connect(on_logout); sl.addWidget(logout)
        main=QWidget(); ml=QVBoxLayout(main)
        heading=QLabel(f"Welcome, {person['full_name']}  •  {person['role']}")
        heading.setStyleSheet("font-size:17pt;font-weight:700;"); ml.addWidget(heading)
        stats=AcademicRepository().dashboard_stats(); cards=QHBoxLayout()
        for label,key in [("Total Students","students"),("Approved Lecturers","lecturers"),("Courses","courses"),("Attendance Today","attendance_today"),("Fees Collected","fees_collected")]:
            card=QFrame(); card.setStyleSheet("background:white;border:1px solid #e0e6ef;border-radius:10px;padding:12px;")
            cl=QVBoxLayout(card); cl.addWidget(QLabel(label)); val=QLabel(str(stats[key])); val.setStyleSheet("font-size:20pt;font-weight:700;color:#2463eb;"); cl.addWidget(val); cards.addWidget(card)
        ml.addLayout(cards); ml.addWidget(QLabel("Recent Students"))
        self.table=QTableWidget(0,4); self.table.setHorizontalHeaderLabels(["Student ID","Name","Programme","Level"]); ml.addWidget(self.table)
        self.load_students()
        ml.addWidget(QLabel("At-Risk Students (GPA below 2.0)"))
        self.risk=QTableWidget(0,3); self.risk.setHorizontalHeaderLabels(["Student ID","Name","GPA"]); ml.addWidget(self.risk)
        self.load_risk()
        outer.addWidget(side); outer.addWidget(main); self.setCentralWidget(root)

    def load_students(self):
        rows=StudentRepository().get_all()[:10]; self.table.setRowCount(len(rows))
        for r,row in enumerate(rows):
            for c,key in enumerate(["student_id","full_name","programme_name","level"]):
                self.table.setItem(r,c,QTableWidgetItem(str(row.get(key,""))))

    def load_risk(self):
        rows=AcademicRepository().at_risk_students(); self.risk.setRowCount(len(rows))
        for i,row in enumerate(rows):
            for j,k in enumerate(["student_id","full_name","gpa"]):
                self.risk.setItem(i,j,QTableWidgetItem(str(row.get(k,""))))

    def navigate(self,name):
        try:
            if name=="University Settings":
                from ui.settings_window import SettingsWindow
                self.child=SettingsWindow(self.university_name)
            elif name=="Manage Users":
                from ui.admin_panel import AdminPanel
                self.child=AdminPanel(self.person,self.university_name)
            elif name=="Students":
                from ui.student_window import StudentWindow
                self.child=StudentWindow(self.person,self.university_name)
            elif name=="Audit Log":
                from ui.audit_window import AuditWindow
                self.child=AuditWindow(self.person,self.university_name)
            elif name=="Reports":
                from ui.reports_window import ReportsWindow
                self.child=ReportsWindow(self.person,self.university_name)
            elif name=="Academic Structure":
                from ui.academic_structure_window import AcademicStructureWindow
                self.child=AcademicStructureWindow(self.person,self.university_name)
            else:
                from ui.academic_windows import DataWindow
                self.child=DataWindow(self.person,self.university_name,name)
            self.child.show()
        except Exception as exc: QMessageBox.warning(self,"Open module",str(exc))
