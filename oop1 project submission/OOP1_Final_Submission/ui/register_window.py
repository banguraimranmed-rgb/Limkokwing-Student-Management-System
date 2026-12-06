from PyQt6.QtWidgets import QWidget,QVBoxLayout,QLineEdit,QPushButton,QLabel,QMessageBox
from ui.base_window import BaseWindow
from services.auth_service import AuthService

class RegisterWindow(BaseWindow):
    def __init__(self, university_name):
        super().__init__(university_name); self.auth = AuthService()
        w=QWidget(); l=QVBoxLayout(w); l.addWidget(QLabel("Register as a Person"))
        self.fields={}
        for key, hint in [("full_name","Full Name"),("username","Username"),("email","Email"),
                          ("phone","Phone"),("password","Password"),("confirm","Confirm Password")]:
            field=QLineEdit(); field.setPlaceholderText(hint)
            if key in {"password","confirm"}: field.setEchoMode(QLineEdit.EchoMode.Password)
            self.fields[key]=field; l.addWidget(field)
        btn=QPushButton("Submit Registration"); btn.clicked.connect(self.submit); l.addWidget(btn)
        l.addWidget(QLabel("Waiting for Admin to assign role. Your account cannot log in yet."))
        self.setCentralWidget(w)

    def submit(self):
        try:
            f=self.fields
            self.auth.register(f["full_name"].text(),f["username"].text(),f["email"].text(),
                               f["phone"].text(),f["password"].text(),f["confirm"].text())
            QMessageBox.information(self,"Registration","Registration received. Waiting for Admin to assign role.")
            self.close()
        except Exception as exc: QMessageBox.warning(self,"Registration",str(exc))
