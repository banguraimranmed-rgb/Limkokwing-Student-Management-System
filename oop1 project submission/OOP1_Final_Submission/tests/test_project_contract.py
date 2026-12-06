import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ProjectContractTests(unittest.TestCase):
    def test_database_bootstrap_scripts_exist(self):
        self.assertTrue((ROOT / "sql" / "01_schema.sql").is_file())
        self.assertTrue((ROOT / "sql" / "02_advanced_features.sql").is_file())

    def test_required_relational_tables_are_defined(self):
        sql = (ROOT / "sql" / "01_schema.sql").read_text(encoding="utf-8").lower()
        for table in (
            "people", "university_settings", "faculties", "departments",
            "programmes", "courses", "students", "enrollments", "attendance",
            "grades", "fees", "payments", "notifications", "audit_log",
        ):
            with self.subTest(table=table):
                self.assertIn(f"create table if not exists {table}", sql)

    def test_advanced_features_are_defined(self):
        sql = (ROOT / "sql" / "02_advanced_features.sql").read_text(encoding="utf-8").lower()
        for token in (
            "create index if not exists", "create or replace view",
            "create or replace function", "create or replace procedure",
            "create trigger", "fn_validate_course_semester", "begin", "for update",
        ):
            with self.subTest(token=token):
                self.assertIn(token, sql)

    def test_python_repositories_match_package_names(self):
        self.assertTrue((ROOT / "repositories" / "academic_repository.py").is_file())
        self.assertTrue((ROOT / "services" / "academic_service.py").is_file())
        self.assertFalse((ROOT / "reposetory").exists())
        self.assertFalse((ROOT / "service").exists())

    def test_student_login_link_is_persisted(self):
        source = (ROOT / "repositories" / "student_repository.py").read_text(encoding="utf-8")
        self.assertIn("person_id", source)

    def test_application_calls_stored_procedures(self):
        academic = (ROOT / "repositories" / "academic_repository.py").read_text(encoding="utf-8")
        fees = (ROOT / "services" / "fee_service.py").read_text(encoding="utf-8")
        self.assertIn("sp_enroll_student", academic)
        self.assertIn("sp_record_fee_payment", fees)


if __name__ == "__main__":
    unittest.main()
