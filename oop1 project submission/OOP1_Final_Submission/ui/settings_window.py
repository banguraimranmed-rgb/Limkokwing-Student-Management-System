from PyQt6.QtWidgets import QWidget,QVBoxLayout,QLineEdit,QComboBox,QPushButton,QLabel,QFileDialog,QMessageBox
from ui.base_window import BaseWindow
from repositories.settings_repository import SettingsRepository

class SettingsWindow(BaseWindow):
    def __init__(self, university_name="University", on_saved=None):
        super().__init__(university_name)
        self.on_saved = on_saved
        self.repo = SettingsRepository()
        self.logo_path = ""
        w=QWidget(); l=QVBoxLayout(w); l.addWidget(QLabel("University Setup"))
        self.fields={}
        for key,hint in [("university_name","University Name"),("country","Country"),
                         ("address","Address"),("phone","Contact Phone"),("email","Contact Email"),
                         ("academic_year","Academic Year (e.g. 2025/2026)")]:
            x=QLineEdit(); x.setPlaceholderText(hint); self.fields[key]=x; l.addWidget(x)
        self.semester=QComboBox(); self.semester.addItems(["Semester 1","Semester 2","Summer"]); l.addWidget(self.semester)
        upload=QPushButton("Upload University Logo"); upload.clicked.connect(self.upload); l.addWidget(upload)
        save=QPushButton("Save University Settings"); save.clicked.connect(self.save); l.addWidget(save)
        existing=self.repo.get()
        if existing:
            for k,x in self.fields.items(): x.setText(str(existing.get(k) or ""))
            self.semester.setCurrentText(existing["current_semester"]); self.logo_path=existing.get("logo_path") or ""
        self.setCentralWidget(w)

    def upload(self):
        path,_=QFileDialog.getOpenFileName(self,"Choose logo","","Images (*.png *.jpg *.jpeg *.bmp)")
        if path: self.logo_path=path

    def save(self):
        try:
            d = {k: v.text().strip() for k, v in self.fields.items()}

            if not d["university_name"] or not d["academic_year"]:
                raise ValueError("University name and academic year are required.")

            d.update(
                logo_path=self.logo_path,
                current_semester=self.semester.currentText()
            )

            self.repo.save(d)

            QMessageBox.information(
                self,
                "Settings",
                "University settings saved successfully!"
            )

            self.close()

            if callable(self.on_saved):
                self.on_saved()

        except Exception as exc:
            QMessageBox.warning(self, "Settings", str(exc))
