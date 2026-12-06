from PyQt6.QtWidgets import QWidget,QVBoxLayout,QTableWidget,QTableWidgetItem,QLabel
from ui.base_window import BaseWindow
from repositories.academic_repository import AcademicRepository

class AuditWindow(BaseWindow):
    def __init__(self, caller, university_name):
        super().__init__(university_name)
        if caller.get("role")!="Admin": raise PermissionError("Admin access required.")
        w=QWidget(); l=QVBoxLayout(w); l.addWidget(QLabel("Audit Log — Recent 500 events"))
        rows=AcademicRepository().audit_entries()
        t=QTableWidget(len(rows),6); t.setHorizontalHeaderLabels(["Time","Actor","Role","Action","Table","Record ID"])
        for i,r in enumerate(rows):
            vals=[r.get("created_at"),r.get("full_name"),r.get("actor_role"),r.get("action"),r.get("table_name"),r.get("record_id")]
            for j,v in enumerate(vals): t.setItem(i,j,QTableWidgetItem(str(v or "")))
        l.addWidget(t); self.setCentralWidget(w)
