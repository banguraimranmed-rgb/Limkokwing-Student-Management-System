-- Presentation SQL for the Student Management System.
-- Run each section deliberately in pgAdmin Query Tool.

-- A. Basic SELECT and JOIN: students with their programme and department.
SELECT s.student_id, s.full_name, p.name AS programme, d.name AS department, s.level
FROM students s
JOIN programmes p ON p.id = s.programme_id
JOIN departments d ON d.id = p.department_id
ORDER BY s.full_name;

-- B. CRUD example: update a student address (replace the student ID first).
-- UPDATE students SET address = 'Updated sample address' WHERE student_id = 'DEMO-2026-0001';

-- C. Enrolment roster for one academic period.
SELECT * FROM v_enrollment_roster
WHERE academic_year = '2026/2027' AND semester = 'Semester 1'
ORDER BY course_code, full_name;

-- D. Aggregate: average score and student count per course.
SELECT c.course_code, c.title, COUNT(g.id) AS graded_students,
       ROUND(AVG(g.total_score), 2) AS average_score
FROM courses c
LEFT JOIN grades g ON g.course_id = c.id
GROUP BY c.id, c.course_code, c.title
ORDER BY c.course_code;

-- E. Use a database view.
SELECT * FROM v_grade_results ORDER BY academic_year DESC, semester, student_id;
SELECT * FROM v_fee_balances ORDER BY balance DESC, student_id;
SELECT * FROM v_attendance_summary ORDER BY attendance_percentage, student_id;

-- F. Function examples (replace the sample student ID as needed).
SELECT fn_student_gpa(id, NULL) AS cumulative_gpa
FROM students WHERE student_id = 'DEMO-2026-0001';
SELECT fn_grade_point(74.50) AS grade_point_for_74_5;

-- G. Stored procedure: enrol a student. This example rolls the inserted record
-- back so it does not alter the demo database after the presentation.
BEGIN;
CALL sp_enroll_student(
    (SELECT id FROM students WHERE student_id = 'DEMO-2026-0001'),
    (SELECT id FROM courses WHERE course_code = 'CSC101'),
    '2027/2028', 'Semester 1', NULL
);
ROLLBACK;

-- H. Stored procedure: payment example. Run only when the demo fee exists;
-- this also rolls back to preserve the sample balance and receipt history.
BEGIN;
CALL sp_record_fee_payment(
    (SELECT id FROM fees WHERE student_id =
        (SELECT id FROM students WHERE student_id = 'DEMO-2026-0001')
     AND academic_year = '2026/2027' AND semester = 'Semester 1'),
    100.00, 'Sample payer', NULL, 'PRESENTATION-ROLLBACK-001', NULL
);
ROLLBACK;

-- I. Explicit COMMIT example: add a presentation marker to the audit log.
-- Execute once only, or use a new action label for another run.
BEGIN;
INSERT INTO audit_log(actor_role, action, table_name, details)
VALUES ('SYSTEM', 'Demonstrated COMMIT during project presentation',
        'presentation_demo', '{"source":"04_presentation_queries.sql"}'::jsonb);
COMMIT;

-- J. ROLLBACK example: the temporary marker must not remain in the audit log.
BEGIN;
INSERT INTO audit_log(actor_role, action, table_name, details)
VALUES ('SYSTEM', 'This row should be rolled back',
        'presentation_demo', '{"expected":"rollback"}'::jsonb);
ROLLBACK;

-- K. Inspect database objects and indexes.
SELECT table_name FROM information_schema.tables
WHERE table_schema = 'public' AND table_type = 'BASE TABLE'
ORDER BY table_name;
SELECT indexname, tablename FROM pg_indexes
WHERE schemaname = 'public' ORDER BY tablename, indexname;
