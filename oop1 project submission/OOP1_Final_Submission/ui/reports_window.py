import csv
from pathlib import Path
from PyQt6.QtWidgets import QWidget,QVBoxLayout,QHBoxLayout,QPushButton,QComboBox,QTableWidget,QTableWidgetItem,QMessageBox,QFileDialog,QLabel
from ui.base_window import BaseWindow
from repositories.academic_repository import AcademicRepository
from openpyxl import Workbook

class ReportsWindow(BaseWindow):
    def __init__(self, caller, university_name):
        super().__init__(university_name); self.caller=caller; self.repo=AcademicRepository()
        w=QWidget(); l=QVBoxLayout(w); l.addWidget(QLabel("Academic Reports and Transcript"))
        row=QHBoxLayout(); self.student=QComboBox()
        for s in self.repo.list_students(): self.student.addItem(f"{s['student_id']} — {s['full_name']}",s["id"])
        show=QPushButton("View Transcript"); show.clicked.connect(self.transcript)
        export=QPushButton("Export Grades CSV"); export.clicked.connect(self.export_csv)
        excel=QPushButton("Export Grades Excel"); excel.clicked.connect(self.export_excel)
        for x in [self.student,show,export,excel]: row.addWidget(x)
        l.addLayout(row); self.table=QTableWidget(0,10); self.table.setHorizontalHeaderLabels(["Student ID","Student","Programme","Course","Title","Year","Semester","Total","Grade","Point"]); l.addWidget(self.table)
        self.setCentralWidget(w)

    def transcript(self):
        try:
            if self.student.currentData() is None: raise ValueError("No student records available.")
            rows=self.repo.student_transcript(self.student.currentData())
            self.table.setRowCount(len(rows))
            keys=["student_id","full_name","programme_name","course_code","title","academic_year","semester","total_score","grade_letter","grade_point"]
            for i,r in enumerate(rows):
                for j,k in enumerate(keys): self.table.setItem(i,j,QTableWidgetItem(str(r.get(k) or "")))
        except Exception as e: QMessageBox.warning(self,"Transcript",str(e))

    def _all_grades(self):
        return self.repo.list_grades()

    def export_csv(self):
        path,_=QFileDialog.getSaveFileName(self,"Export grades","grades.csv","CSV (*.csv)")
        if not path: return
        rows=self._all_grades()
        keys=["student_id","full_name","course_code","academic_year","semester","continuous_assessment","exam_score","total_score","grade_letter","grade_point"]
        with open(path,"w",newline="",encoding="utf-8-sig") as f:
            writer=csv.DictWriter(f,fieldnames=keys); writer.writeheader()
            for r in rows: writer.writerow({k:r.get(k) for k in keys})
        QMessageBox.information(self,"Export","CSV export completed.")

    def export_excel(self):
        path,_=QFileDialog.getSaveFileName(self,"Export grades","grades.xlsx","Excel (*.xlsx)")
        if not path: return
        rows=self._all_grades(); keys=["student_id","full_name","course_code","academic_year","semester","continuous_assessment","exam_score","total_score","grade_letter","grade_point"]
        wb=Workbook(); ws=wb.active; ws.title="Grades"; ws.append(keys)
        for r in rows: ws.append([r.get(k) for k in keys])
        wb.save(path); QMessageBox.information(self,"Export","Excel export completed.")
