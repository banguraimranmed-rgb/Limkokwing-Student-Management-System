from PyQt6.QtWidgets import QWidget,QVBoxLayout,QHBoxLayout,QLineEdit,QComboBox,QPushButton,QTableWidget,QTableWidgetItem,QMessageBox,QSpinBox,QDoubleSpinBox,QTabWidget,QLabel
from ui.base_window import BaseWindow
from repositories.academic_repository import AcademicRepository

class AcademicStructureWindow(BaseWindow):

    def __init__(self, caller, university_name):
        super().__init__(university_name)
        self.caller = caller
        self.repo = AcademicRepository()

        self.selected_faculty_id = None
        self.selected_department_id = None
        self.selected_programme_id = None

        if caller.get("role") not in {"Admin", "Registrar"}:
            raise PermissionError("Admin or Registrar access required.")

        tabs = QTabWidget()
        tabs.addTab(self._faculty(), "Faculties")
        tabs.addTab(self._department(), "Departments")
        tabs.addTab(self._programme(), "Programmes")

        self.setCentralWidget(tabs)

    def _table(self, layout, headers):
        t=QTableWidget(0,len(headers)); t.setHorizontalHeaderLabels(headers); layout.addWidget(t); return t

    def _populate(self,t,rows,keys):
        t.setRowCount(len(rows))
        for i,r in enumerate(rows):
            for j,k in enumerate(keys): t.setItem(i,j,QTableWidgetItem(str(r.get(k) or "")))

    def _faculty(self):
        w = QWidget()
        l = QVBoxLayout(w)
        row = QHBoxLayout()

        self.fac_name = QLineEdit()
        self.fac_name.setPlaceholderText("Faculty name")

        self.fac_dean = QComboBox()
        for p in self.repo.list_people():
            self.fac_dean.addItem(p["full_name"], p["id"])

        add_btn = QPushButton("Add Faculty")
        add_btn.clicked.connect(self.add_faculty)

        edit_btn = QPushButton("Edit Faculty")
        edit_btn.clicked.connect(self.edit_faculty)

        delete_btn = QPushButton("Delete Faculty")
        delete_btn.clicked.connect(self.delete_faculty)

        row.addWidget(self.fac_name)
        row.addWidget(self.fac_dean)
        row.addWidget(add_btn)
        row.addWidget(edit_btn)
        row.addWidget(delete_btn)

        l.addLayout(row)

        self.fac_table = self._table(
            l, ["ID", "Faculty", "Dean"]
        )

        self.fac_table.itemSelectionChanged.connect(
            self.select_faculty
        )

        self.refresh_faculties()

        return w

    def refresh_faculties(self):
        self._populate(
            self.fac_table,
            self.repo.list_faculties(),
            ["id", "name", "dean_name"]
        )

    def add_faculty(self):
        try:
            name = self.fac_name.text().strip()

            if not name:
                raise ValueError("Faculty name is required.")

            self.repo.save_faculty(
                name,
                self.fac_dean.currentData()
            )

            QMessageBox.information(
                self, "Faculty", "Faculty added successfully."
            )

            self.refresh_faculties()
            self.fac_name.clear()
            self.selected_faculty_id = None

        except Exception as e:
            QMessageBox.warning(self, "Faculty", str(e))

    def select_faculty(self):
        selected_row = self.fac_table.currentRow()

        if selected_row < 0:
            self.selected_faculty_id = None
            return

        self.selected_faculty_id = int(
            self.fac_table.item(selected_row, 0).text()
        )

        self.fac_name.setText(
            self.fac_table.item(selected_row, 1).text()
        )

        faculties = self.repo.list_faculties()

        for faculty in faculties:
            if faculty["id"] == self.selected_faculty_id:
                dean_id = faculty["dean_id"]
                index = self.fac_dean.findData(dean_id)

                if index >= 0:
                    self.fac_dean.setCurrentIndex(index)

                break

    def edit_faculty(self):
        try:
            if self.selected_faculty_id is None:
                raise ValueError("Please select a faculty first.")

            name = self.fac_name.text().strip()

            if not name:
                raise ValueError("Faculty name is required.")

            self.repo.save_faculty(
                name,
                self.fac_dean.currentData(),
                self.selected_faculty_id
            )

            QMessageBox.information(
                self, "Faculty", "Faculty updated successfully."
            )

            self.refresh_faculties()
            self.selected_faculty_id = None
            self.fac_table.clearSelection()
            self.fac_name.clear()

        except Exception as e:
            QMessageBox.warning(self, "Faculty", str(e))

    def delete_faculty(self):
        try:
            if self.selected_faculty_id is None:
                raise ValueError("Please select a faculty first.")

            reply = QMessageBox.question(
                self,
                "Delete Faculty",
                "Are you sure you want to delete this faculty?",
                QMessageBox.StandardButton.Yes |
                QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.Yes:
                self.repo.delete(
                    "faculties",
                    self.selected_faculty_id
                )

                QMessageBox.information(
                    self, "Faculty", "Faculty deleted successfully."
                )

                self.refresh_faculties()
                self.selected_faculty_id = None
                self.fac_table.clearSelection()
                self.fac_name.clear()

        except Exception as e:
            QMessageBox.warning(self, "Faculty", str(e))


    def _department(self):
        w = QWidget()
        l = QVBoxLayout(w)
        row = QHBoxLayout()

        self.dep_name = QLineEdit()
        self.dep_name.setPlaceholderText("Department name")

        self.dep_fac = QComboBox()
        for f in self.repo.list_faculties():
            self.dep_fac.addItem(f["name"], f["id"])

        self.dep_hod = QComboBox()
        for p in self.repo.list_people():
            self.dep_hod.addItem(p["full_name"], p["id"])

        add_btn = QPushButton("Add Department")
        add_btn.clicked.connect(self.add_department)

        edit_btn = QPushButton("Edit Department")
        edit_btn.clicked.connect(self.edit_department)

        delete_btn = QPushButton("Delete Department")
        delete_btn.clicked.connect(self.delete_department)

        for x in [self.dep_name, self.dep_fac, self.dep_hod,
                  add_btn, edit_btn, delete_btn]:
            row.addWidget(x)

        l.addLayout(row)

        self.dep_table = self._table(
            l, ["ID", "Department", "Faculty"]
        )
        self.dep_table.itemSelectionChanged.connect(
            self.select_department
        )

        self.refresh_departments()
        return w

    def refresh_departments(self):
        self._populate(
            self.dep_table,
            self.repo.list_departments(),
            ["id", "name", "faculty_name"]
        )

    def add_department(self):
        try:
            name = self.dep_name.text().strip()

            if not name or self.dep_fac.currentData() is None:
                raise ValueError(
                    "Enter a department name and select a faculty."
                )

            self.repo.save_department(
                name,
                self.dep_fac.currentData(),
                self.dep_hod.currentData()
            )

            self.refresh_departments()
            self.dep_name.clear()
            self.selected_department_id = None

            QMessageBox.information(
                self, "Department", "Department added successfully."
            )

        except Exception as e:
            QMessageBox.warning(self, "Department", str(e))

    def select_department(self):
        selected_row = self.dep_table.currentRow()

        if selected_row < 0:
            self.selected_department_id = None
            return

        self.selected_department_id = int(
            self.dep_table.item(selected_row, 0).text()
        )

        self.dep_name.setText(
            self.dep_table.item(selected_row, 1).text()
        )

        departments = self.repo.list_departments()

        for department in departments:
            if department["id"] == self.selected_department_id:

                faculty_index = self.dep_fac.findData(
                    department["faculty_id"]
                )
                if faculty_index >= 0:
                    self.dep_fac.setCurrentIndex(faculty_index)

                hod_index = self.dep_hod.findData(
                    department["hod_id"]
                )
                if hod_index >= 0:
                    self.dep_hod.setCurrentIndex(hod_index)

                break

    def edit_department(self):
        try:
            if self.selected_department_id is None:
                raise ValueError("Please select a department first.")

            name = self.dep_name.text().strip()

            if not name or self.dep_fac.currentData() is None:
                raise ValueError(
                    "Enter a department name and select a faculty."
                )

            self.repo.save_department(
                name,
                self.dep_fac.currentData(),
                self.dep_hod.currentData(),
                self.selected_department_id
            )

            self.refresh_departments()
            self.dep_name.clear()
            self.selected_department_id = None

            QMessageBox.information(
                self, "Department", "Department updated successfully."
            )

        except Exception as e:
            QMessageBox.warning(self, "Department", str(e))

    def delete_department(self):
        try:
            if self.selected_department_id is None:
                raise ValueError("Please select a department first.")

            reply = QMessageBox.question(
                self,
                "Delete Department",
                "Are you sure you want to delete this department?",
                QMessageBox.StandardButton.Yes |
                QMessageBox.StandardButton.No
            )

            if reply != QMessageBox.StandardButton.Yes:
                return

            self.repo.delete(
                "departments", self.selected_department_id
            )

            self.refresh_departments()
            self.dep_name.clear()
            self.selected_department_id = None

            QMessageBox.information(
                self, "Department", "Department deleted successfully."
            )

        except Exception as e:
            QMessageBox.warning(self, "Department", str(e))

    def _programme(self):
        w = QWidget()
        l = QVBoxLayout(w)
        row = QHBoxLayout()

        self.prog_name = QLineEdit()
        self.prog_name.setPlaceholderText("Programme name")

        self.prog_dep = QComboBox()
        for d in self.repo.list_departments():
            self.prog_dep.addItem(
                d["name"] + " — " + d["faculty_name"], d["id"]
            )

        self.prog_years = QSpinBox()
        self.prog_years.setRange(1, 10)
        self.prog_years.setValue(4)

        self.prog_fee = QDoubleSpinBox()
        self.prog_fee.setDecimals(0)
        self.prog_fee.setMaximum(999999999)
        self.prog_fee.setPrefix("Fee ")

        add_btn = QPushButton("Add Programme")
        add_btn.clicked.connect(self.add_programme)

        edit_btn = QPushButton("Edit Programme")
        edit_btn.clicked.connect(self.edit_programme)

        delete_btn = QPushButton("Delete Programme")
        delete_btn.clicked.connect(self.delete_programme)

        for x in [
            self.prog_name, self.prog_dep, self.prog_years,
            self.prog_fee, add_btn, edit_btn, delete_btn
        ]:
            row.addWidget(x)

        l.addLayout(row)

        self.prog_table = self._table(
            l, ["ID", "Programme", "Department", "Duration", "Fee / Semester"]
        )

        self.prog_table.itemSelectionChanged.connect(
            self.select_programme
        )

        self.refresh_programmes()
        return w

    def refresh_departments(self):
        departments = self.repo.list_departments()

        self._populate(
            self.dep_table,
            departments,
            ["id", "name", "faculty_name"]
        )

        # Refresh the Programme department dropdown
        if hasattr(self, "prog_dep"):
            current_department_id = self.prog_dep.currentData()

            self.prog_dep.clear()

            for department in departments:
                self.prog_dep.addItem(
                    department["name"] + " — " + department["faculty_name"],
                    department["id"]
                )

            # Keep the previous selection if it still exists
            index = self.prog_dep.findData(current_department_id)

            if index >= 0:
                self.prog_dep.setCurrentIndex(index)



    def refresh_programmes(self):
        self._populate(
            self.prog_table,
            self.repo.list_programmes(),
            ["id", "name", "department_name", "duration_years", "fee_per_semester"]
        )

    def add_programme(self):
        try:
            name = self.prog_name.text().strip()
            department_id = self.prog_dep.currentData()

            if not name:
                raise ValueError("Programme name is required.")

            if department_id is None:
                raise ValueError("Please select a department.")

            self.repo.save_programme(
                name,
                department_id,
                self.prog_years.value(),
                self.prog_fee.value()
            )

            QMessageBox.information(
                self,
                "Programme",
                "Programme added successfully."
            )

            self.refresh_programmes()

            # Reset the form
            self.selected_programme_id = None
            self.prog_table.clearSelection()
            self.prog_name.clear()
            self.prog_years.setValue(4)
            self.prog_fee.setValue(0)

        except Exception as e:
            QMessageBox.warning(self, "Programme", str(e))

    def select_programme(self):
        selected_row = self.prog_table.currentRow()

        if selected_row < 0:
            self.selected_programme_id = None
            return

        self.selected_programme_id = int(
            self.prog_table.item(selected_row, 0).text()
        )

        self.prog_name.setText(
            self.prog_table.item(selected_row, 1).text()
        )

        department_id = self.repo.get_programme_department_id(
            self.selected_programme_id
        )

        if department_id is not None:
            index = self.prog_dep.findData(department_id)
            if index >= 0:
                self.prog_dep.setCurrentIndex(index)

        self.prog_years.setValue(
            int(self.prog_table.item(selected_row, 3).text())
        )

        self.prog_fee.setValue(
            float(self.prog_table.item(selected_row, 4).text())
        )

    def edit_programme(self):
        try:
            if self.selected_programme_id is None:
                raise ValueError("Please select a programme from the table first.")

            name = self.prog_name.text().strip()
            department_id = self.prog_dep.currentData()

            if not name or department_id is None:
                raise ValueError("Programme name and department are required.")

            self.repo.save_programme(
                name,
                department_id,
                self.prog_years.value(),
                self.prog_fee.value(),
                self.selected_programme_id
            )

            QMessageBox.information(
                self, "Programme", "Programme updated successfully."
            )

            self.refresh_programmes()

            # Reset the form after updating
            self.selected_programme_id = None
            self.prog_table.clearSelection()
            self.prog_name.clear()
            self.prog_years.setValue(4)
            self.prog_fee.setValue(0)

        except Exception as e:
            QMessageBox.warning(self, "Programme", str(e))

    def delete_programme(self):
        try:
            if self.selected_programme_id is None:
                raise ValueError("Please select a programme from the table first.")

            reply = QMessageBox.question(
                self,
                "Delete Programme",
                "Are you sure you want to delete this programme?",
                QMessageBox.StandardButton.Yes |
                QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.Yes:
                self.repo.delete("programmes", self.selected_programme_id)

                QMessageBox.information(
                    self, "Programme", "Programme deleted successfully."
                )

                self.refresh_programmes()
                self.selected_programme_id = None
                self.prog_name.clear()
                self.prog_years.setValue(4)
                self.prog_fee.setValue(0)

        except Exception as e:
            QMessageBox.warning(self, "Programme", str(e))
