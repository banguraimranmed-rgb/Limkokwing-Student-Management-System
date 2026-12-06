from PyQt6.QtWidgets import QMainWindow
from ui.theme import APP_STYLE

class BaseWindow(QMainWindow):
    def __init__(self, university_name="University"):
        super().__init__()
        self.university_name = university_name or "University"
        self.setStyleSheet(APP_STYLE)
        self.setWindowTitle(f"{self.university_name} | Student Management System")
        self.resize(1180, 760)
