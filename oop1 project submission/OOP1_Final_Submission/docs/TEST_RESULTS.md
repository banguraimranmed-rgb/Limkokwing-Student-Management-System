# Database and Application Test Results

This file separates automated tests run while preparing the package from manual tests the group reported running on its Windows computer with PyCharm, PostgreSQL and pgAdmin.

## 1. Automated tests run during package preparation

Command (run from `Database_Systems/`):

```powershell
python -m unittest discover -s tests -v
```

| Check | Result | Notes |
|---|---|---|
| Python unit and project-contract tests | **PASS – 13 tests** | All 13 tests completed successfully in the package preparation environment. |
| Source/project structure checks | **PASS** | Test suite checks schema scripts, advanced-feature definitions, repository package naming, procedure calls and student login linking. |

These automated checks do not replace testing on the group's target Windows machine and live PostgreSQL server.

## 2. Manual tests reported by the group on Windows / PostgreSQL

The group confirmed the following operations during the guided local test session. Some screenshots are included in `docs/testing_evidence/`; not every operation had a separate screenshot.

| Area | Test performed | Group-reported result | Screenshot/evidence note |
|---|---|---|---|
| PostgreSQL setup | Created `student_management_system_db`, configured `.env`, ran `python database.py` | Successful | Setup was confirmed in chat; no separate screenshot retained here. |
| Demo setup | Ran `python seed_demo.py` | Successful | Confirmed in chat. |
| PyQt6 application | Ran `python main.py` and opened the application | Successful | Student, grading, fee and report window captures included. |
| Students | Registered a test student, searched and updated the record | Successful | Student screen capture included; actions also confirmed in chat. |
| Enrolment | Enrolled a student and checked duplicate prevention in the application | Successful | Confirmed in chat. |
| Attendance | Saved an attendance record | Successful | Confirmed in chat; attendance view output also checked. |
| Grades | Saved CA and examination marks and viewed results | Successful | Grading window capture included; save operation confirmed in chat. |
| Finance | Created a fee, recorded a partial payment, then settled the balance | Successful | Payment/receipt window capture included; refreshed balance and settlement confirmed in chat. |
| Reports and exports | Viewed transcript and exported CSV and Excel files | Successful | Reports window capture included; exports confirmed in chat. |
| Advanced-object inventory | Queried views, indexes, functions, procedures and trigger event metadata | Successful | pgAdmin inventory screenshots included. Displayed counts: 5 views, 44 index entries, 8 functions, 2 procedures, 23 trigger-event rows. |
| Views | Queried all five views and retrieved the corresponding records | Successful | All five were confirmed in chat; selected pgAdmin output not separately captured. |
| Functions | Tested `fn_grade_point`, `fn_fee_balance` and `fn_student_gpa` | Successful | Results confirmed in chat. |
| Stored procedure – enrolment | Called `sp_enroll_student` against an existing enrolment and verified duplicate rejection | Successful | pgAdmin notice: `PASSED: Duplicate enrolment was rejected.` |
| Stored procedure – payment | Called `sp_record_fee_payment` inside a transaction and rolled the test back | Successful | Result confirmed in chat. |
| Triggers | Tested grade-result calculation and audit logging in a transaction, then rolled back | Successful | Result confirmed in chat. |
| Transactions | Demonstrated `BEGIN`, `COMMIT` and `ROLLBACK` using a temporary test table | Successful | pgAdmin screenshot shows only the committed row remains. |
| SQL CRUD | Demonstrated temporary-table create/insert/select, update and delete | Successful | Screenshots include the initial two-row table; update and delete were confirmed in chat. |
| Index verification | Queried `pg_indexes` for schema indexes and definitions | Successful | Confirmed in chat. |
| PostgreSQL backup | Created a Custom-format backup of `student_management_system_db` in pgAdmin | Successful | Confirmed in chat;

## 3. Advanced-object count clarification

The local pgAdmin inventory query returned 23 rows from `information_schema.triggers`. This view can return more than one row for a trigger defined for multiple events. The SQL source contains **9 distinct `CREATE TRIGGER` definitions**. Do not describe the 23 metadata rows as 23 distinct trigger objects.

The 44 index entries shown by `pg_indexes` include indexes created for primary-key and uniqueness constraints as well as explicit performance indexes. The advanced SQL file defines 17 explicit `CREATE INDEX` statements.
