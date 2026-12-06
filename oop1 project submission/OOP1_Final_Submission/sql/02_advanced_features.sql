-- Advanced PostgreSQL features used by the application and presentation.

-- Indexes for frequent joins, filters, and reporting.
CREATE INDEX IF NOT EXISTS idx_people_role_status ON people(role, status);
CREATE INDEX IF NOT EXISTS idx_people_assigned_department ON people(assigned_department);
CREATE INDEX IF NOT EXISTS idx_people_assigned_course ON people(assigned_course);
CREATE INDEX IF NOT EXISTS idx_departments_faculty ON departments(faculty_id);
CREATE INDEX IF NOT EXISTS idx_programmes_department ON programmes(department_id);
CREATE INDEX IF NOT EXISTS idx_students_programme_level ON students(programme_id, level);
CREATE INDEX IF NOT EXISTS idx_students_name_lower ON students(lower(full_name));
CREATE INDEX IF NOT EXISTS idx_courses_programme ON courses(programme_id);
CREATE INDEX IF NOT EXISTS idx_courses_lecturer ON courses(lecturer_id) WHERE lecturer_id IS NOT NULL;
CREATE INDEX IF NOT EXISTS idx_enrollments_course_period ON enrollments(course_id, academic_year, semester);
CREATE INDEX IF NOT EXISTS idx_enrollments_student_period ON enrollments(student_id, academic_year, semester);
CREATE INDEX IF NOT EXISTS idx_attendance_date_course ON attendance(attendance_date, course_id);
CREATE INDEX IF NOT EXISTS idx_grades_student_period ON grades(student_id, academic_year, semester);
CREATE INDEX IF NOT EXISTS idx_fees_student_period ON fees(student_id, academic_year, semester);
CREATE INDEX IF NOT EXISTS idx_payments_fee_paid_at ON payments(fee_id, paid_at DESC);
CREATE INDEX IF NOT EXISTS idx_audit_created_at ON audit_log(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_notifications_user_unread ON notifications(user_id, created_at DESC) WHERE is_read = FALSE;

-- Grade-point function: same illustrative grading policy used by GradeService.
CREATE OR REPLACE FUNCTION fn_grade_point(p_total NUMERIC)
RETURNS NUMERIC(3,2)
LANGUAGE SQL
IMMUTABLE
STRICT
AS $$
    SELECT CASE
        WHEN p_total >= 80 THEN 4.00::NUMERIC
        WHEN p_total >= 70 THEN 3.00::NUMERIC
        WHEN p_total >= 60 THEN 2.00::NUMERIC
        WHEN p_total >= 50 THEN 1.00::NUMERIC
        WHEN p_total >= 40 THEN 0.50::NUMERIC
        ELSE 0.00::NUMERIC
    END;
$$;

CREATE OR REPLACE FUNCTION fn_student_gpa(
    p_student_id BIGINT,
    p_academic_year VARCHAR DEFAULT NULL
)
RETURNS NUMERIC(4,2)
LANGUAGE SQL
STABLE
AS $$
    SELECT COALESCE(ROUND(AVG(g.grade_point)::NUMERIC, 2), 0.00)::NUMERIC(4,2)
    FROM grades AS g
    WHERE g.student_id = p_student_id
      AND (p_academic_year IS NULL OR g.academic_year = p_academic_year);
$$;

CREATE OR REPLACE FUNCTION fn_fee_balance(p_fee_id BIGINT)
RETURNS NUMERIC(12,2)
LANGUAGE SQL
STABLE
AS $$
    SELECT f.balance FROM fees AS f WHERE f.id = p_fee_id;
$$;

-- Trigger: compute grade letter, point, and remark in the database so direct
-- SQL writes cannot bypass the application's grading rules.
CREATE OR REPLACE FUNCTION fn_set_grade_result()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
    v_total NUMERIC(5,2);
BEGIN
    v_total := NEW.continuous_assessment + NEW.exam_score;
    IF v_total >= 80 THEN
        NEW.grade_letter := 'A'; NEW.grade_point := 4.00; NEW.remark := 'Excellent';
    ELSIF v_total >= 70 THEN
        NEW.grade_letter := 'B'; NEW.grade_point := 3.00; NEW.remark := 'Very Good';
    ELSIF v_total >= 60 THEN
        NEW.grade_letter := 'C'; NEW.grade_point := 2.00; NEW.remark := 'Good';
    ELSIF v_total >= 50 THEN
        NEW.grade_letter := 'D'; NEW.grade_point := 1.00; NEW.remark := 'Pass';
    ELSIF v_total >= 40 THEN
        NEW.grade_letter := 'E'; NEW.grade_point := 0.50; NEW.remark := 'Marginal Pass';
    ELSE
        NEW.grade_letter := 'F'; NEW.grade_point := 0.00; NEW.remark := 'Fail';
    END IF;
    NEW.updated_at := CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$;
DROP TRIGGER IF EXISTS trg_set_grade_result ON grades;
CREATE TRIGGER trg_set_grade_result
BEFORE INSERT OR UPDATE OF continuous_assessment, exam_score
ON grades
FOR EACH ROW EXECUTE FUNCTION fn_set_grade_result();

-- Trigger: a grade must belong to a student enrolled in that exact course period.
CREATE OR REPLACE FUNCTION fn_validate_grade_enrollment()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM enrollments e
        WHERE e.student_id = NEW.student_id
          AND e.course_id = NEW.course_id
          AND e.academic_year = NEW.academic_year
          AND e.semester = NEW.semester
    ) THEN
        RAISE EXCEPTION 'Student % is not enrolled in course % for % %',
            NEW.student_id, NEW.course_id, NEW.academic_year, NEW.semester
            USING ERRCODE = '23514';
    END IF;
    RETURN NEW;
END;
$$;
DROP TRIGGER IF EXISTS trg_validate_grade_enrollment ON grades;
CREATE TRIGGER trg_validate_grade_enrollment
BEFORE INSERT OR UPDATE OF student_id, course_id, academic_year, semester
ON grades
FOR EACH ROW EXECUTE FUNCTION fn_validate_grade_enrollment();

-- Trigger: enrolment semester must match the semester assigned to the course.
CREATE OR REPLACE FUNCTION fn_validate_course_semester()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
    v_course_semester VARCHAR(20);
BEGIN
    SELECT c.semester INTO v_course_semester
    FROM courses c WHERE c.id = NEW.course_id;

    IF v_course_semester IS NULL THEN
        RAISE EXCEPTION 'Selected course does not exist.' USING ERRCODE = '23503';
    END IF;
    IF NEW.semester <> v_course_semester THEN
        RAISE EXCEPTION 'Enrolment semester must match the course semester (%).', v_course_semester
            USING ERRCODE = '23514';
    END IF;
    RETURN NEW;
END;
$$;
DROP TRIGGER IF EXISTS trg_validate_course_semester ON enrollments;
CREATE TRIGGER trg_validate_course_semester
BEFORE INSERT OR UPDATE OF course_id, semester
ON enrollments
FOR EACH ROW EXECUTE FUNCTION fn_validate_course_semester();

-- Trigger: attendance can only be recorded for a student/course combination
-- that has an enrollment record.
CREATE OR REPLACE FUNCTION fn_validate_attendance_enrollment()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM enrollments e
        WHERE e.student_id = NEW.student_id AND e.course_id = NEW.course_id
    ) THEN
        RAISE EXCEPTION 'Attendance requires an existing student course enrollment.'
            USING ERRCODE = '23514';
    END IF;
    RETURN NEW;
END;
$$;
DROP TRIGGER IF EXISTS trg_validate_attendance_enrollment ON attendance;
CREATE TRIGGER trg_validate_attendance_enrollment
BEFORE INSERT OR UPDATE OF student_id, course_id
ON attendance
FOR EACH ROW EXECUTE FUNCTION fn_validate_attendance_enrollment();

-- Generic audit trigger. It records the affected row as JSONB. Where possible,
-- it resolves the actor from entered_by, marked_by, received_by, or session context.
CREATE OR REPLACE FUNCTION fn_audit_row_change()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
DECLARE
    v_data JSONB;
    v_record_id BIGINT;
    v_actor_id BIGINT;
    v_actor_role VARCHAR(20);
BEGIN
    IF TG_OP = 'DELETE' THEN
        v_data := to_jsonb(OLD);
    ELSE
        v_data := to_jsonb(NEW);
    END IF;

    v_record_id := NULLIF(v_data ->> 'id', '')::BIGINT;
    v_actor_id := COALESCE(
        NULLIF(current_setting('app.actor_id', TRUE), '')::BIGINT,
        NULLIF(v_data ->> 'entered_by', '')::BIGINT,
        NULLIF(v_data ->> 'marked_by', '')::BIGINT,
        NULLIF(v_data ->> 'received_by', '')::BIGINT
    );

    SELECT p.role INTO v_actor_role FROM people p WHERE p.id = v_actor_id;
    v_actor_role := COALESCE(
        NULLIF(current_setting('app.actor_role', TRUE), ''),
        v_actor_role,
        'SYSTEM'
    );

    INSERT INTO audit_log(actor_id, actor_role, action, table_name, record_id, details)
    VALUES (v_actor_id, v_actor_role, TG_OP, TG_TABLE_NAME, v_record_id, v_data);

    IF TG_OP = 'DELETE' THEN
        RETURN OLD;
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_audit_enrollments ON enrollments;
CREATE TRIGGER trg_audit_enrollments
AFTER INSERT OR UPDATE OR DELETE ON enrollments
FOR EACH ROW EXECUTE FUNCTION fn_audit_row_change();
DROP TRIGGER IF EXISTS trg_audit_attendance ON attendance;
CREATE TRIGGER trg_audit_attendance
AFTER INSERT OR UPDATE OR DELETE ON attendance
FOR EACH ROW EXECUTE FUNCTION fn_audit_row_change();
DROP TRIGGER IF EXISTS trg_audit_grades ON grades;
CREATE TRIGGER trg_audit_grades
AFTER INSERT OR UPDATE OR DELETE ON grades
FOR EACH ROW EXECUTE FUNCTION fn_audit_row_change();
DROP TRIGGER IF EXISTS trg_audit_fees ON fees;
CREATE TRIGGER trg_audit_fees
AFTER INSERT OR UPDATE OR DELETE ON fees
FOR EACH ROW EXECUTE FUNCTION fn_audit_row_change();
DROP TRIGGER IF EXISTS trg_audit_payments ON payments;
CREATE TRIGGER trg_audit_payments
AFTER INSERT OR UPDATE OR DELETE ON payments
FOR EACH ROW EXECUTE FUNCTION fn_audit_row_change();

-- Views for the frontend, reports, and demonstration queries.
CREATE OR REPLACE VIEW v_student_academic_profile AS
SELECT s.id, s.student_id, s.full_name, s.gender, s.age, s.level,
       p.name AS programme_name, d.name AS department_name, f.name AS faculty_name,
       fn_student_gpa(s.id, NULL) AS cumulative_gpa
FROM students s
JOIN programmes p ON p.id = s.programme_id
JOIN departments d ON d.id = p.department_id
JOIN faculties f ON f.id = d.faculty_id;

CREATE OR REPLACE VIEW v_enrollment_roster AS
SELECT e.id AS enrollment_id, e.academic_year, e.semester,
       s.id AS student_pk, s.student_id, s.full_name,
       c.id AS course_pk, c.course_code, c.title AS course_title,
       p.name AS programme_name
FROM enrollments e
JOIN students s ON s.id = e.student_id
JOIN courses c ON c.id = e.course_id
JOIN programmes p ON p.id = c.programme_id;

CREATE OR REPLACE VIEW v_grade_results AS
SELECT g.id, s.student_id, s.full_name, c.course_code, c.title AS course_title,
       g.academic_year, g.semester, g.continuous_assessment, g.exam_score,
       g.total_score, g.grade_letter, g.grade_point, g.remark
FROM grades g
JOIN students s ON s.id = g.student_id
JOIN courses c ON c.id = g.course_id;

CREATE OR REPLACE VIEW v_fee_balances AS
SELECT f.id AS fee_id, s.student_id, s.full_name, f.amount_due,
       f.amount_paid, f.balance, f.status, f.academic_year, f.semester
FROM fees f
JOIN students s ON s.id = f.student_id;

CREATE OR REPLACE VIEW v_attendance_summary AS
SELECT s.id AS student_pk, s.student_id, s.full_name,
       c.course_code, c.title AS course_title,
       COUNT(a.id) AS sessions,
       COUNT(a.id) FILTER (WHERE a.status IN ('Present', 'Late')) AS attended,
       CASE WHEN COUNT(a.id) = 0 THEN 0::NUMERIC
            ELSE ROUND(100.0 * COUNT(a.id) FILTER (WHERE a.status IN ('Present', 'Late')) / COUNT(a.id), 2)
       END AS attendance_percentage
FROM students s
JOIN attendance a ON a.student_id = s.id
JOIN courses c ON c.id = a.course_id
GROUP BY s.id, s.student_id, s.full_name, c.id, c.course_code, c.title;

-- Stored procedure: transactional course enrolment with a useful duplicate check.
CREATE OR REPLACE PROCEDURE sp_enroll_student(
    IN p_student_id BIGINT,
    IN p_course_id BIGINT,
    IN p_academic_year VARCHAR,
    IN p_semester VARCHAR,
    OUT p_enrollment_id BIGINT
)
LANGUAGE plpgsql
AS $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM enrollments
        WHERE student_id = p_student_id AND course_id = p_course_id
          AND academic_year = p_academic_year AND semester = p_semester
    ) THEN
        RAISE EXCEPTION 'This student is already enrolled in the selected course and academic period.'
            USING ERRCODE = '23505';
    END IF;

    INSERT INTO enrollments(student_id, course_id, academic_year, semester)
    VALUES (p_student_id, p_course_id, p_academic_year, p_semester)
    RETURNING id INTO p_enrollment_id;
END;
$$;

-- Stored procedure: locks the fee row, prevents overpayment, updates the
-- generated balance/status, and writes the receipt as one atomic operation.
CREATE OR REPLACE PROCEDURE sp_record_fee_payment(
    IN p_fee_id BIGINT,
    IN p_amount NUMERIC,
    IN p_paid_by VARCHAR,
    IN p_received_by BIGINT,
    IN p_receipt_no VARCHAR,
    OUT p_payment_id BIGINT
)
LANGUAGE plpgsql
AS $$
DECLARE
    v_amount_due NUMERIC(12,2);
    v_amount_paid NUMERIC(12,2);
BEGIN
    IF p_amount IS NULL OR p_amount <= 0 THEN
        RAISE EXCEPTION 'Payment must be greater than zero.' USING ERRCODE = '22023';
    END IF;
    IF p_paid_by IS NULL OR length(btrim(p_paid_by)) = 0 THEN
        RAISE EXCEPTION 'Payer name is required.' USING ERRCODE = '22023';
    END IF;

    SELECT amount_due, amount_paid
      INTO v_amount_due, v_amount_paid
      FROM fees
     WHERE id = p_fee_id
     FOR UPDATE;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Fee record % was not found.', p_fee_id USING ERRCODE = 'P0002';
    END IF;
    IF v_amount_paid + p_amount > v_amount_due THEN
        RAISE EXCEPTION 'Payment exceeds the outstanding balance.' USING ERRCODE = '23514';
    END IF;

    UPDATE fees SET amount_paid = amount_paid + p_amount WHERE id = p_fee_id;

    INSERT INTO payments(fee_id, amount, receipt_no, paid_by, received_by)
    VALUES (p_fee_id, p_amount, p_receipt_no, p_paid_by, p_received_by)
    RETURNING id INTO p_payment_id;
END;
$$;
