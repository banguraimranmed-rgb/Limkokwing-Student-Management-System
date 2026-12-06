import sys
from PyQt6.QtWidgets import QApplication, QMessageBox
from database import initialize_database
from ui.login_window import LoginWindow
from ui.dashboard_window import DashboardWindow
from repositories.settings_repository import SettingsRepository
from ui.settings_window import SettingsWindow
from ui.theme import APP_STYLE

def main():
    app = QApplication(sys.argv)
    app.setStyleSheet(APP_STYLE)
    windows = []

    def show_login():
        login=LoginWindow(open_dashboard)
        windows.append(login); login.show()

    def open_dashboard(person):
        if person.get("role") == "Student":
            from ui.student_portal import StudentPortal
            from repositories.settings_repository import SettingsRepository
            settings = SettingsRepository().get() or {}
            dashboard = StudentPortal(person, settings.get("university_name", "University"), show_login)
        else:
            dashboard = DashboardWindow(person, show_login)
        windows.append(dashboard)
        dashboard.show()

    try:
        initialize_database()
        settings=SettingsRepository().get()
        if not settings:
            setup=SettingsWindow(on_saved=show_login)
            windows.append(setup); setup.show()
        else:
            show_login()
    except Exception as exc:
        QMessageBox.critical(None,"Startup error",
            f"Could not connect to PostgreSQL or initialize schema.\\n\\n{exc}")
        return 1
    return app.exec()

if __name__=="__main__":
    raise SystemExit(main())
