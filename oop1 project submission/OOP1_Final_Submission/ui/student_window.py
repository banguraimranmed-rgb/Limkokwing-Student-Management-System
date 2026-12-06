from PyQt6.QtWidgets import (QWidget,QVBoxLayout,QHBoxLayout,QLineEdit,QComboBox,QPushButton,
                             QTableWidget,QTableWidgetItem,QMessageBox,QDateEdit,QSpinBox,QLabel)
from PyQt6.QtCore import QDate
from ui.base_window import BaseWindow
from repositories.student_repository import StudentRepository
from services.student_service import StudentService
from database import get_connection

class StudentWindow(BaseWindow):
    def __init__(self, caller, university_name):
        super().__init__(university_name); self.caller=caller; self.repo=StudentRepository(); self.service=StudentService()
        if caller.get("role") not in {"Admin","Registrar"}: raise PermissionError("Student administration is restricted to Admin and Registrar.")
        w=QWidget(); l=QVBoxLayout(w)
        searchrow=QHBoxLayout(); self.search=QLineEdit(); self.search.setPlaceholderText("Search name, student ID or programme")
        sb=QPushButton("Search"); sb.clicked.connect(self.load)
        searchrow.addWidget(self.search); searchrow.addWidget(sb); l.addLayout(searchrow)
        form=QHBoxLayout(); self.fields={}
        for key,hint in [("full_name","Student full name"),("guardian_name","Guardian name"),("guardian_phone","Guardian phone"),("address","Address")]:
            x=QLineEdit(); x.setPlaceholderText(hint); self.fields[key]=x; form.addWidget(x)
        self.gender=QComboBox(); self.gender.addItems(["Male","Female","Other"]); form.addWidget(self.gender)
        self.dob=QDateEdit(); self.dob.setCalendarPopup(True); self.dob.setDate(QDate.currentDate().addYears(-20)); form.addWidget(self.dob)
        self.age=QSpinBox(); self.age.setRange(16,60); self.age.setValue(20); form.addWidget(self.age)
        self.programme=QComboBox(); self.programme.setPlaceholderText("Programme"); self.load_programmes(); form.addWidget(self.programme)
        self.level=QComboBox(); self.level.addItems(["Year 1","Year 2","Year 3","Year 4","Year 5","Year 6"]); form.addWidget(self.level)
        self.person_link=QComboBox(); self.person_link.addItem("No login linked",None)
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute("SELECT id,full_name FROM people WHERE role='Student' AND status='Approved' ORDER BY full_name")
            for account in cur.fetchall(): self.person_link.addItem(account["full_name"],account["id"])
        form.addWidget(self.person_link)
        l.addLayout(form); self.save_button=QPushButton("Add Student"); self.save_button.clicked.connect(self.add_student); l.addWidget(self.save_button)
        self.table=QTableWidget(0,5); self.table.setHorizontalHeaderLabels(["ID","Student ID","Name","Programme","Level"]); l.addWidget(self.table)
        self.table.cellClicked.connect(self.select_student)
        delete=QPushButton("Delete Selected Student"); delete.clicked.connect(self.delete_student); l.addWidget(delete)
        self.selected=None; self.load(); self.setCentralWidget(w)

    def load_programmes(self):
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute("SELECT id,name FROM programmes ORDER BY name")
            for r in cur.fetchall(): self.programme.addItem(r["name"],r["id"])

    def load(self):
        rows=self.repo.search(self.search.text()) if self.search.text() else self.repo.get_all()
        self.table.setRowCount(len(rows))
        for i,r in enumerate(rows):
            for j,k in enumerate(["id","student_id","full_name","programme_name","level"]):
                self.table.setItem(i,j,QTableWidgetItem(str(r.get(k,""))))

    def add_student(self):
        try:
            if self.programme.currentData() is None: raise ValueError("Create a programme before adding students.")
            from datetime import date
            year=date.today().year
            d={k:v.text().strip() for k,v in self.fields.items()}
            d.update(gender=self.gender.currentText(),date_of_birth=self.dob.date().toPyDate(),
                     age=self.age.value(),programme_id=self.programme.currentData(),
                     level=self.level.currentText(),created_by=self.caller["id"],person_id=self.person_link.currentData(),
                     student_id=self.repo.next_student_id(year) if not self.selected else None)
            if self.selected: d["id"]=self.selected
            self.service.save(d); self.load()
            QMessageBox.information(self,"Students","Student record updated." if self.selected else f"Student created: {d['student_id']}")
            self.selected=None; self.save_button.setText("Add Student")
            for x in self.fields.values(): x.clear()
        except Exception as exc: QMessageBox.warning(self,"Student",str(exc))

    def select_student(self,row,col):
        self.selected=int(self.table.item(row,0).text())
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute("SELECT * FROM students WHERE id=%s",(self.selected,))
            record=cur.fetchone()
        if record:
            for key in ["full_name","guardian_name","guardian_phone","address"]:
                self.fields[key].setText(record.get(key) or "")
            self.gender.setCurrentText(record["gender"])
            self.dob.setDate(QDate(record["date_of_birth"].year,record["date_of_birth"].month,record["date_of_birth"].day))
            self.age.setValue(record["age"]); self.level.setCurrentText(record["level"])
            person_idx = self.person_link.findData(record.get("person_id"))
            self.person_link.setCurrentIndex(person_idx if person_idx >= 0 else 0)
            idx=self.programme.findData(record["programme_id"])
            if idx>=0: self.programme.setCurrentIndex(idx)
            self.save_button.setText("Update Selected Student")

    def delete_student(self):
        try:
            if not self.selected: raise ValueError("Select a student first.")
            self.service.delete(self.caller,self.selected); self.selected=None; self.save_button.setText("Add Student"); self.load()
        except Exception as exc: QMessageBox.warning(self,"Delete student",str(exc))
