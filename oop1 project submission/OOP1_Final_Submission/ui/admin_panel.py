from PyQt6.QtWidgets import (QWidget,QVBoxLayout,QHBoxLayout,QTableWidget,QTableWidgetItem,
                             QPushButton,QComboBox,QLabel,QMessageBox,QLineEdit,QGroupBox)
from ui.base_window import BaseWindow
from repositories.people_repository import PeopleRepository
from services.role_service import RoleService

class AdminPanel(BaseWindow):
    def __init__(self, caller, university_name):
        super().__init__(university_name)
        if caller.get("role") != "Admin" or caller.get("status") != "Approved":
            raise PermissionError("Approved Admin access required.")
        self.caller=caller; self.people=PeopleRepository(); self.roles=RoleService()
        w=QWidget(); l=QVBoxLayout(w); l.addWidget(QLabel("Pending People — Approve and Assign Role"))
        self.table=QTableWidget(0,5); self.table.setHorizontalHeaderLabels(["ID","Name","Username","Email","Phone"]); l.addWidget(self.table)
        controls=QHBoxLayout(); self.role=QComboBox(); self.role.addItems(["Admin","Lecturer","Student","Registrar"])
        self.person_id=QLineEdit(); self.person_id.setPlaceholderText("Selected Person ID")
        self.department=QLineEdit(); self.department.setPlaceholderText("Department ID (optional)")
        self.course=QLineEdit(); self.course.setPlaceholderText("Course ID (optional)")
        assign=QPushButton("Approve + Assign Role"); assign.clicked.connect(self.assign)
        reject=QPushButton("Reject"); reject.clicked.connect(self.reject)
        for x in [self.person_id,self.role,self.department,self.course,assign,reject]: controls.addWidget(x)
        l.addLayout(controls)
        self._admin_form(l)
        self.load(); self.setCentralWidget(w)

    def _admin_form(self, layout):
        box=QGroupBox("Create Admin (Admin-only)"); row=QHBoxLayout(box); self.admin_fields={}
        for k,h in [("full_name","Full Name"),("username","Username"),("email","Email"),("phone","Phone"),("password","Password")]:
            x=QLineEdit(); x.setPlaceholderText(h)
            if k=="password": x.setEchoMode(QLineEdit.EchoMode.Password)
            self.admin_fields[k]=x; row.addWidget(x)
        b=QPushButton("Create Admin"); b.clicked.connect(self.create_admin); row.addWidget(b); layout.addWidget(box)

    def load(self):
        rows=self.people.get_pending(); self.table.setRowCount(len(rows))
        for i,row in enumerate(rows):
            for j,k in enumerate(["id","full_name","username","email","phone"]):
                self.table.setItem(i,j,QTableWidgetItem(str(row.get(k) or "")))
        self.table.cellClicked.connect(self.select_row)

    def select_row(self,row,col):
        self.person_id.setText(self.table.item(row,0).text())

    def assign(self):
        try:
            pid=int(self.person_id.text())
            dep=int(self.department.text()) if self.department.text().strip() else None
            course=int(self.course.text()) if self.course.text().strip() else None
            self.roles.assign_role(self.caller,pid,self.role.currentText(),dep,course)
            QMessageBox.information(self,"Users","Role assigned and account approved."); self.load()
        except Exception as exc: QMessageBox.warning(self,"Assign role",str(exc))

    def reject(self):
        try:
            self.roles.approve_or_reject(self.caller,int(self.person_id.text()),"Rejected")
            self.load()
        except Exception as exc: QMessageBox.warning(self,"Reject",str(exc))

    def create_admin(self):
        try:
            d={k:v.text().strip() for k,v in self.admin_fields.items()}
            if not all(d.values()): raise ValueError("Complete all Admin fields.")
            self.roles.create_admin(self.caller,d)
            QMessageBox.information(self,"Admin","Admin account created.")
            for x in self.admin_fields.values(): x.clear()
        except Exception as exc: QMessageBox.warning(self,"Create Admin",str(exc))
