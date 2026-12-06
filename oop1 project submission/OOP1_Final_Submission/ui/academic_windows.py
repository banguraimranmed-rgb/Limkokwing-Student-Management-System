from datetime import date
from PyQt6.QtWidgets import (QWidget,QVBoxLayout,QHBoxLayout,QLabel,QLineEdit,QPushButton,
    QComboBox,QTableWidget,QTableWidgetItem,QMessageBox,QSpinBox,QDoubleSpinBox,QDateEdit,
    QTabWidget,QFormLayout,QGroupBox,QFileDialog)
from PyQt6.QtCore import QDate
from ui.base_window import BaseWindow
from repositories.academic_repository import AcademicRepository
from repositories.student_repository import StudentRepository
from services.academic_service import AcademicService
from services.fee_service import FeeService
from database import get_connection

class DataWindow(BaseWindow):
    def __init__(self, caller, university_name, mode):
        super().__init__(university_name); self.caller=caller; self.mode=mode
        self.repo=AcademicRepository(); self.service=AcademicService()
        self.selected_course_id = None
        self.selected_enrollment_id = None
        w=QWidget(); root=QVBoxLayout(w)
        tabs=QTabWidget(); root.addWidget(tabs)
        if mode=="Courses": tabs.addTab(self._courses_tab(),"Courses")
        elif mode=="Enrollments": tabs.addTab(self._enroll_tab(),"Enrollments")
        elif mode=="Attendance": tabs.addTab(self._attendance_tab(),"Attendance")
        elif mode=="Grades": tabs.addTab(self._grades_tab(),"Grades")
        elif mode=="Fees": tabs.addTab(self._fees_tab(),"Fees & Payments")
        self.setCentralWidget(w)

    def _table(self, parent, headers):
        t=QTableWidget(0,len(headers)); t.setHorizontalHeaderLabels(headers); parent.addWidget(t); return t

    def _fill(self, table, rows, keys):
        table.setRowCount(len(rows))
        for i,row in enumerate(rows):
            for j,key in enumerate(keys):
                table.setItem(i,j,QTableWidgetItem(str(row.get(key,"") if row.get(key) is not None else "")))

    def _combo(self, rows, label):
        c=QComboBox(); c.setPlaceholderText(label)
        for r in rows:
            if r.get("course_code"):
                label = f"{r['course_code']} - {r.get('title', '')} ({r.get('semester', '')})".strip()
            else:
                label = r.get("name") or r.get("full_name") or "Record"
            c.addItem(str(label), r["id"])
        return c


    def _courses_tab(self):
        w = QWidget()
        l = QVBoxLayout(w)
        form = QHBoxLayout()

        self.code = QLineEdit()
        self.code.setPlaceholderText("Course code")

        self.title = QLineEdit()
        self.title.setPlaceholderText("Course title")

        self.credits = QSpinBox()
        self.credits.setRange(1, 30)
        self.credits.setValue(3)

        self.programme = self._combo(
            self.repo.list_programmes(), "Programme"
        )

        self.semester = QComboBox()
        self.semester.addItems(
            ["Semester 1", "Semester 2", "Summer"]
        )

        self.lecturer = self._combo(
            self.repo.list_people("Lecturer"), "Lecturer (optional)"
        )

        add_btn = QPushButton("Add Course")
        add_btn.clicked.connect(self.save_course)

        edit_btn = QPushButton("Edit Course")
        edit_btn.clicked.connect(self.edit_course)

        delete_btn = QPushButton("Delete Course")
        delete_btn.clicked.connect(self.delete_course)

        for x in [
            self.code, self.title, self.credits,
            self.programme, self.semester, self.lecturer,
            add_btn, edit_btn, delete_btn
        ]:
            form.addWidget(x)

        l.addLayout(form)

        self.course_table = self._table(
            l,
            ["ID", "Code", "Title", "Credits",
             "Programme", "Semester", "Lecturer"]
        )

        self.course_table.itemSelectionChanged.connect(
            self.select_course
        )

        self.load_courses()
        return w


    def load_courses(self):
        rows=self.repo.list_courses(self.caller["id"] if self.caller["role"]=="Lecturer" else None)
        self._fill(self.course_table,rows,["id","course_code","title","credit_hours","programme_name","semester","lecturer_name"])

    def save_course(self):
        try:
            if self.caller["role"] not in {"Admin","Registrar"}: raise PermissionError("Only Admin or Registrar can create courses.")
            if not self.code.text().strip() or not self.title.text().strip() or self.programme.currentData() is None:
                raise ValueError("Enter course code, title and programme.")
            self.repo.save_course(self.code.text().strip(),self.title.text().strip(),self.credits.value(),
                self.programme.currentData(),self.semester.currentText(),self.lecturer.currentData())
            self.load_courses(); QMessageBox.information(self,"Courses","Course saved.")
        except Exception as e: QMessageBox.warning(self,"Courses",str(e))

    def select_course(self):
        selected_row = self.course_table.currentRow()

        if selected_row < 0:
            self.selected_course_id = None
            return

        self.selected_course_id = int(
            self.course_table.item(selected_row, 0).text()
        )

        self.code.setText(
            self.course_table.item(selected_row, 1).text()
        )

        self.title.setText(
            self.course_table.item(selected_row, 2).text()
        )

        self.credits.setValue(
            int(self.course_table.item(selected_row, 3).text())
        )

        course = None
        for item in self.repo.list_courses():
            if item["id"] == self.selected_course_id:
                course = item
                break

        if course:
            index = self.programme.findData(course["programme_id"])
            if index >= 0:
                self.programme.setCurrentIndex(index)

            self.semester.setCurrentText(course["semester"])

            lecturer_index = self.lecturer.findData(course["lecturer_id"])
            if lecturer_index >= 0:
                self.lecturer.setCurrentIndex(lecturer_index)

    def edit_course(self):
        try:
            if self.caller["role"] not in {"Admin", "Registrar"}:
                raise PermissionError("Only Admin or Registrar can edit courses.")

            if self.selected_course_id is None:
                raise ValueError("Please select a course first.")

            if (
                    not self.code.text().strip()
                    or not self.title.text().strip()
                    or self.programme.currentData() is None
            ):
                raise ValueError("Enter course code, title and programme.")

            self.repo.save_course(
                self.code.text().strip(),
                self.title.text().strip(),
                self.credits.value(),
                self.programme.currentData(),
                self.semester.currentText(),
                self.lecturer.currentData(),
                record_id=self.selected_course_id
            )

            self.load_courses()
            self.selected_course_id = None
            self.code.clear()
            self.title.clear()
            self.credits.setValue(3)

            QMessageBox.information(
                self, "Courses", "Course updated successfully."
            )

        except Exception as e:
            QMessageBox.warning(self, "Courses", str(e))
    def delete_course(self):
        try:
            if self.caller["role"] not in {"Admin", "Registrar"}:
                raise PermissionError("Only Admin or Registrar can delete courses.")

            if self.selected_course_id is None:
                raise ValueError("Please select a course first.")

            reply = QMessageBox.question(
                self,
                "Delete Course",
                "Are you sure you want to delete this course?",
                QMessageBox.StandardButton.Yes |
                QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.Yes:
                self.repo.delete("courses", self.selected_course_id)

                self.selected_course_id = None
                self.code.clear()
                self.title.clear()
                self.credits.setValue(3)

                self.load_courses()

                QMessageBox.information(
                    self, "Courses", "Course deleted successfully."
                )

        except Exception as e:
            QMessageBox.warning(self, "Courses", str(e))

    def _enroll_tab(self):
        w = QWidget()
        l = QVBoxLayout(w)
        form = QHBoxLayout()

        self.en_student = self._combo(
            self.repo.list_students(), "Student"
        )

        self.en_course = self._combo(
            self.repo.list_courses(), "Course"
        )

        self.en_year = QLineEdit(
            str(date.today().year) + "/" + str(date.today().year + 1)
        )

        self.en_sem = QComboBox()
        self.en_sem.addItems(
            ["Semester 1", "Semester 2", "Summer"]
        )
        self.en_course.currentIndexChanged.connect(self.sync_enrollment_semester)
        self.sync_enrollment_semester()

        enroll_btn = QPushButton("Enroll")
        enroll_btn.clicked.connect(self.do_enroll)

        edit_btn = QPushButton("Edit Enrollment")
        edit_btn.clicked.connect(self.edit_enrollment)

        delete_btn = QPushButton("Delete Enrollment")
        delete_btn.clicked.connect(self.delete_enrollment)

        for x in [
            self.en_student, self.en_course, self.en_year,
            self.en_sem, enroll_btn, edit_btn, delete_btn
        ]:
            form.addWidget(x)

        l.addLayout(form)

        self.en_table = self._table(
            l,
            ["ID", "Student PK", "Course PK", "Student ID",
             "Student", "Course", "Title", "Year", "Semester"]
        )

        self.en_table.setColumnHidden(1, True)
        self.en_table.setColumnHidden(2, True)

        self.en_table.itemSelectionChanged.connect(
            self.select_enrollment
        )

        self.load_enrollments()

        return w

    def sync_enrollment_semester(self):
        course_id = self.en_course.currentData()
        if course_id is None:
            return
        for course in self.repo.list_courses():
            if course["id"] == course_id:
                index = self.en_sem.findText(course["semester"])
                if index >= 0:
                    self.en_sem.setCurrentIndex(index)
                return

    def load_enrollments(self):
        rows = self.repo.list_enrollments()

        self._fill(
            self.en_table,
            rows,
            [
                "id", "student_pk", "course_pk", "student_id",
                "full_name", "course_code", "title",
                "academic_year", "semester"
            ]
        )

    def select_enrollment(self):
        selected_row = self.en_table.currentRow()

        if selected_row < 0:
            self.selected_enrollment_id = None
            return

        self.selected_enrollment_id = int(
            self.en_table.item(selected_row, 0).text()
        )

        student_id = int(self.en_table.item(selected_row, 1).text())
        course_id = int(self.en_table.item(selected_row, 2).text())

        student_index = self.en_student.findData(student_id)
        if student_index >= 0:
            self.en_student.setCurrentIndex(student_index)

        course_index = self.en_course.findData(course_id)
        if course_index >= 0:
            self.en_course.setCurrentIndex(course_index)

        self.en_year.setText(
            self.en_table.item(selected_row, 7).text()
        )

        self.en_sem.setCurrentText(
            self.en_table.item(selected_row, 8).text()
        )


    def do_enroll(self):
        try:
            self._require({"Admin", "Registrar"})

            if None in (
                self.en_student.currentData(),
                self.en_course.currentData()
            ):
                raise ValueError("Select a student and course.")

            self.repo.enroll(
                self.en_student.currentData(),
                self.en_course.currentData(),
                self.en_year.text().strip(),
                self.en_sem.currentText()
            )

            self.selected_enrollment_id = None
            self.load_enrollments()

        except Exception as e:
            QMessageBox.warning(self, "Enrollment", str(e))

    def edit_enrollment(self):
        try:
            self._require({"Admin", "Registrar"})

            if self.selected_enrollment_id is None:
                raise ValueError("Please select an enrollment first.")

            if None in (
                self.en_student.currentData(),
                self.en_course.currentData()
            ):
                raise ValueError("Select a student and course.")

            self.repo.update_enrollment(
                self.en_student.currentData(),
                self.en_course.currentData(),
                self.en_year.text().strip(),
                self.en_sem.currentText(),
                self.selected_enrollment_id
            )

            self.selected_enrollment_id = None
            self.load_enrollments()

            QMessageBox.information(
                self, "Enrollment", "Enrollment updated successfully."
            )

        except Exception as e:
            QMessageBox.warning(self, "Enrollment", str(e))

    def delete_enrollment(self):
        try:
            self._require({"Admin", "Registrar"})

            if self.selected_enrollment_id is None:
                raise ValueError("Please select an enrollment first.")

            reply = QMessageBox.question(
                self,
                "Delete Enrollment",
                "Are you sure you want to delete this enrollment?",
                QMessageBox.StandardButton.Yes |
                QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.No:
                return

            self.repo.delete_enrollment(self.selected_enrollment_id)

            self.selected_enrollment_id = None
            self.load_enrollments()

            QMessageBox.information(
                self, "Enrollment", "Enrollment deleted successfully."
            )

        except Exception as e:
            QMessageBox.warning(self, "Enrollment", str(e))

    def _attendance_tab(self):
        w=QWidget(); l=QVBoxLayout(w); form=QHBoxLayout()
        self.att_course=self._combo(self.repo.list_courses(self.caller["id"] if self.caller["role"]=="Lecturer" else None),"Course")
        self.att_student=self._combo(self.repo.list_students(),"Student")
        self.att_date=QDateEdit(); self.att_date.setCalendarPopup(True); self.att_date.setDate(QDate.currentDate())
        self.att_status=QComboBox(); self.att_status.addItems(["Present","Absent","Late"])
        b=QPushButton("Save Attendance"); b.clicked.connect(self.do_attendance)
        for x in [self.att_course,self.att_student,self.att_date,self.att_status,b]: form.addWidget(x)
        l.addLayout(form); self.att_table=self._table(l,["Date","Student ID","Student","Course","Status"])
        self.load_attendance(); return w

    def load_attendance(self):
        self._fill(self.att_table,self.repo.list_attendance(),["attendance_date","student_id","full_name","course_code","status"])

    def do_attendance(self):
        try:
            if None in (self.att_course.currentData(),self.att_student.currentData()): raise ValueError("Select course and student.")
            self.service.mark_attendance(self.caller,self.att_student.currentData(),self.att_course.currentData(),
                                         self.att_date.date().toPyDate(),self.att_status.currentText())
            self.load_attendance()
        except Exception as e: QMessageBox.warning(self,"Attendance",str(e))

    def _grades_tab(self):
        w=QWidget(); l=QVBoxLayout(w); form=QHBoxLayout()
        self.gr_student=self._combo(self.repo.list_students(),"Student")
        self.gr_course=self._combo(self.repo.list_courses(self.caller["id"] if self.caller["role"]=="Lecturer" else None),"Course")
        self.ca=QDoubleSpinBox(); self.ca.setRange(0,40); self.ca.setSuffix(" CA / 40")
        self.exam=QDoubleSpinBox(); self.exam.setRange(0,60); self.exam.setSuffix(" Exam / 60")
        self.gr_year=QLineEdit(str(date.today().year)+"/"+str(date.today().year+1))
        self.gr_sem=QComboBox(); self.gr_sem.addItems(["Semester 1","Semester 2","Summer"])
        self.preview=QLabel("Total: —  | Grade: —"); self.ca.valueChanged.connect(self.preview_grade); self.exam.valueChanged.connect(self.preview_grade)
        b=QPushButton("Save Grade"); b.clicked.connect(self.do_grade)
        for x in [self.gr_student,self.gr_course,self.ca,self.exam,self.gr_year,self.gr_sem,self.preview,b]: form.addWidget(x)
        l.addLayout(form); self.gr_table=self._table(l,["Student ID","Student","Course","Year","Semester","CA","Exam","Total","Grade","Point"])
        self._fill(self.gr_table,self.repo.list_grades(),["student_id","full_name","course_code","academic_year","semester","continuous_assessment","exam_score","total_score","grade_letter","grade_point"])
        return w

    def preview_grade(self):
        from services.grade_service import GradeService
        try:
            r=GradeService.calculate(self.ca.value(),self.exam.value())
            self.preview.setText(f"Total: {r['total_score']}  | Grade: {r['grade_letter']}  | GPA point: {r['grade_point']} — {r['remark']}")
        except ValueError: self.preview.setText("Check score ranges.")

    def do_grade(self):
        try:
            if None in (self.gr_student.currentData(),self.gr_course.currentData()): raise ValueError("Select student and course.")
            self.service.save_grade(self.caller,self.gr_student.currentData(),self.gr_course.currentData(),
                self.ca.value(),self.exam.value(),self.gr_year.text().strip(),self.gr_sem.currentText())
            self._fill(self.gr_table,self.repo.list_grades(),["student_id","full_name","course_code","academic_year","semester","continuous_assessment","exam_score","total_score","grade_letter","grade_point"])
        except Exception as e: QMessageBox.warning(self,"Grades",str(e))

    def _fees_tab(self):
        w=QWidget(); l=QVBoxLayout(w); form=QHBoxLayout()
        self.fee_student=self._combo(self.repo.list_students(),"Student")
        self.fee_due=QDoubleSpinBox(); self.fee_due.setMaximum(999999999); self.fee_due.setPrefix("Due ")
        self.fee_year=QLineEdit(str(date.today().year)+"/"+str(date.today().year+1))
        self.fee_sem=QComboBox(); self.fee_sem.addItems(["Semester 1","Semester 2","Summer"])
        create=QPushButton("Create Fee"); create.clicked.connect(self.create_fee)
        for x in [self.fee_student,self.fee_due,self.fee_year,self.fee_sem,create]: form.addWidget(x)
        l.addLayout(form)
        payrow=QHBoxLayout(); self.fee_id=QLineEdit(); self.fee_id.setPlaceholderText("Fee record ID")
        self.pay_amount=QDoubleSpinBox(); self.pay_amount.setMaximum(999999999); self.pay_amount.setPrefix("Payment ")
        self.paid_by=QLineEdit(); self.paid_by.setPlaceholderText("Payer name")
        pay=QPushButton("Record Payment"); pay.clicked.connect(self.pay_fee)
        for x in [self.fee_id,self.pay_amount,self.paid_by,pay]: payrow.addWidget(x)
        l.addLayout(payrow); self.fee_table=self._table(l,["ID","Student","Due","Paid","Balance","Status","Year","Semester"])
        self.load_fees(); return w

    def load_fees(self):
        with get_connection() as conn, conn.cursor() as cur:
            cur.execute("""SELECT f.*,s.full_name FROM fees f JOIN students s ON s.id=f.student_id ORDER BY f.id DESC""")
            rows=cur.fetchall()
        self._fill(self.fee_table,rows,["id","full_name","amount_due","amount_paid","balance","status","academic_year","semester"])

    def create_fee(self):
        try:
            self._require({"Admin","Registrar"})
            if self.fee_student.currentData() is None: raise ValueError("Select a student.")
            with get_connection() as conn, conn.cursor() as cur:
                cur.execute("""INSERT INTO fees(student_id,amount_due,academic_year,semester)
                    VALUES(%s,%s,%s,%s)""",(self.fee_student.currentData(),self.fee_due.value(),self.fee_year.text().strip(),self.fee_sem.currentText()))
            self.load_fees()
        except Exception as e: QMessageBox.warning(self,"Fees",str(e))

    def pay_fee(self):
        try:
            self._require({"Admin","Registrar"})
            if not self.fee_id.text().strip() or not self.paid_by.text().strip(): raise ValueError("Enter fee ID and payer name.")
            from datetime import datetime
            receipt=f"REC-{datetime.now().strftime('%Y%m%d%H%M%S%f')}"
            FeeService().record_payment(int(self.fee_id.text()),self.pay_amount.value(),self.paid_by.text().strip(),self.caller["id"],receipt)
            from repositories.settings_repository import SettingsRepository
            university=SettingsRepository().get() or {}
            QMessageBox.information(self,"Payment",
                f"{university.get('university_name','University')}\\n"
                f"Payment Receipt\\nReceipt No: {receipt}\\n"
                f"Amount: {self.pay_amount.value():,.2f}\\n"
                f"Payer: {self.paid_by.text().strip()}\\n"
                f"Logo file: {university.get('logo_path') or 'Not configured'}")
            self.load_fees()
        except Exception as e: QMessageBox.warning(self,"Payment",str(e))

    def _require(self, roles):
        if self.caller.get("role") not in roles: raise PermissionError("Your role cannot perform this action.")
