-- Fictional sample records for classroom demonstrations only.
-- Run after initialize_database() or after executing 01_schema and 02_advanced_features.

INSERT INTO faculties(name)
VALUES ('Faculty of Computing')
ON CONFLICT (name) DO NOTHING;

INSERT INTO departments(name, faculty_id)
SELECT 'Computing', f.id
FROM faculties f
WHERE f.name = 'Faculty of Computing'
ON CONFLICT (faculty_id, name) DO NOTHING;

INSERT INTO programmes(name, department_id, duration_years, fee_per_semester)
SELECT 'BSc Computer Science', d.id, 4, 1500.00
FROM departments d
JOIN faculties f ON f.id = d.faculty_id
WHERE d.name = 'Computing'
  AND f.name = 'Faculty of Computing'
ON CONFLICT (department_id, name) DO NOTHING;

INSERT INTO courses(course_code, title, credit_hours, programme_id, semester)
SELECT 'CSC101', 'Introduction to Computer Science', 3, p.id, 'Semester 1'
FROM programmes p
JOIN departments d ON d.id = p.department_id
WHERE p.name = 'BSc Computer Science' AND d.name = 'Computing'
ON CONFLICT (course_code) DO NOTHING;

INSERT INTO students(student_id, full_name, gender, date_of_birth, age,
                     programme_id, level, guardian_name, guardian_phone, address)
SELECT 'DEMO-2026-0001', 'Amina Example', 'Female', DATE '2005-06-15', 21,
       p.id, 'Year 1', 'Example Guardian', '0000000000', 'Sample address - fictional'
FROM programmes p
WHERE p.name = 'BSc Computer Science'
ON CONFLICT (student_id) DO NOTHING;

INSERT INTO enrollments(student_id, course_id, academic_year, semester)
SELECT s.id, c.id, '2026/2027', 'Semester 1'
FROM students s CROSS JOIN courses c
WHERE s.student_id = 'DEMO-2026-0001' AND c.course_code = 'CSC101'
ON CONFLICT (student_id, course_id, academic_year, semester) DO NOTHING;

INSERT INTO grades(student_id, course_id, continuous_assessment, exam_score,
                   academic_year, semester)
SELECT s.id, c.id, 32.00, 45.00, '2026/2027', 'Semester 1'
FROM students s CROSS JOIN courses c
WHERE s.student_id = 'DEMO-2026-0001' AND c.course_code = 'CSC101'
ON CONFLICT (student_id, course_id, academic_year, semester) DO NOTHING;

INSERT INTO fees(student_id, amount_due, academic_year, semester)
SELECT s.id, 1500.00, '2026/2027', 'Semester 1'
FROM students s
WHERE s.student_id = 'DEMO-2026-0001'
ON CONFLICT (student_id, academic_year, semester) DO NOTHING;
