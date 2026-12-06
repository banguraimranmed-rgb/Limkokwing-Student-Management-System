from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QMessageBox,
    QFrame,
    QFileDialog
)

from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt

from ui.base_window import BaseWindow
from services.auth_service import AuthService
from repositories.settings_repository import SettingsRepository

class LoginWindow(BaseWindow):
    def __init__(self, on_login):
        settings = SettingsRepository().get()
        name = settings["university_name"] if settings else "University"
        super().__init__(name)
        self.on_login = on_login
        self.auth = AuthService()
        body = QWidget(); layout = QHBoxLayout(body); layout.setContentsMargins(0,0,0,0)
        brand = QFrame(); brand.setStyleSheet("background:#101d35;")
        bl = QVBoxLayout(brand)
        title = QLabel(name); title.setStyleSheet("color:white;font-size:24pt;font-weight:700;")
        subtitle = QLabel("QUALITY EDUCATION • UN SDG 4")
        subtitle.setStyleSheet("color:#a9c7ff;font-size:12pt;")
        bl.addStretch()
        if settings and settings.get("logo_path"):
            logo=QLabel()
            pix=QPixmap(settings["logo_path"])
            if not pix.isNull(): logo.setPixmap(pix.scaledToWidth(180))
            bl.addWidget(logo)
        bl.addWidget(title); bl.addWidget(subtitle)
        bl.addWidget(QLabel("A connected, accountable university community."))
        bl.addStretch()
        panel = QWidget(); pl = QVBoxLayout(panel); pl.setContentsMargins(70,90,70,90)
        pl.addWidget(QLabel("Welcome back")); pl.addWidget(QLabel("Sign in to your account"))
        self.username = QLineEdit(); self.username.setPlaceholderText("Username")
        self.password = QLineEdit(); self.password.setPlaceholderText("Password"); self.password.setEchoMode(QLineEdit.EchoMode.Password)
        login = QPushButton("Login"); login.clicked.connect(self.do_login)
        register = QPushButton("Register as Person"); register.clicked.connect(self.open_register)
        pl.addWidget(self.username); pl.addWidget(self.password); pl.addWidget(login); pl.addWidget(register); pl.addStretch()
        layout.addWidget(brand, 1); layout.addWidget(panel, 1); self.setCentralWidget(body)

    def do_login(self):
        try:
            person = self.auth.login(self.username.text(), self.password.text())
            self.on_login(person)
        except Exception as exc:
            QMessageBox.warning(self, "Sign in", str(exc))

    def open_register(self):
        from ui.register_window import RegisterWindow
        self.register_window = RegisterWindow(self.university_name)
        self.register_window.show()
