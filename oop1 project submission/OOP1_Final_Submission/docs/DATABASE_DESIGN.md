# Database Analysis and Design

## Project scope

The PostgreSQL database is the persistence layer for the supplied Python/PyQt6 Student Management System. It supports registration and login, university academic structure, student profiles, course enrolment, attendance, grading, finance, reports, and audit history.

## Main entities

| Entity | Purpose | Primary key | Main relationships |
|---|---|---|---|
| `people` | Login identities, roles, approval status | `id` | Optional student profile; assigned department/course; audit and activity actor |
| `university_settings` | University name, contacts, academic period, logo path | `id` | Application configuration |
| `faculties` | University faculties | `id` | One faculty has many departments; optional dean is a person |
| `departments` | Departments within faculties | `id` | One department has many programmes; optional HOD is a person |
| `programmes` | Programmes and duration/semester fees | `id` | One programme has many students and courses |
| `courses` | Course catalogue and lecturer assignment | `id` | Belongs to a programme; may be assigned to a lecturer |
| `students` | Student academic profile | `id` | Belongs to a programme; optional one-to-one login in `people` |
| `enrollments` | Student-course relationship by academic period | `id` | Resolves the many-to-many relationship between students and courses |
| `attendance` | Daily attendance per student/course | `id` | Belongs to a student and course; marked by a person |
| `grades` | Assessment components and grade outcome | `id` | Belongs to a student and course; entered by a person |
| `fees` | Student fee obligation by academic period | `id` | Belongs to a student and has many payments |
| `payments` | Fee receipts | `id` | Belongs to one fee; received by a person |
| `notifications` | User notifications | `id` | Belongs to a person |
| `audit_log` | Application/database activity history | `id` | Optional actor reference to `people` |

## Relationships and cardinality

- Faculty **1-to-many** Department.
- Department **1-to-many** Programme.
- Programme **1-to-many** Student and Course.
- Student **many-to-many** Course through Enrolment, with academic year and semester stored on the relationship.
- Student **1-to-many** Attendance, Grade, and Fee records.
- Course **1-to-many** Attendance and Grade records.
- Fee **1-to-many** Payment records.
- Person **0-or-1-to-1** Student profile through the unique nullable `students.person_id` relationship.
- Person may be assigned to an academic department/course and may create or mark operational records.

## Normalization notes (up to Third Normal Form)

**First Normal Form (1NF):** attributes store single values. Course enrolments, grades, attendance sessions, fee accounts, and payments are separate rows, not comma-separated lists or repeating groups.

**Second Normal Form (2NF):** entity tables use single-column surrogate primary keys. The student-course academic-period relationship is stored in `enrollments`; attributes describing that relationship are not duplicated in `students` or `courses`. A unique constraint prevents repeated enrolment for the same student, course, year, and semester.

**Third Normal Form (3NF):** faculty, department, programme, and course descriptions are stored once in their own tables and referenced through foreign keys. Student profiles reference programmes instead of repeating programme and department descriptions. Fee payments are stored separately from the fee account. The grade total, fee balance, and fee status are generated/calculated database values rather than manually repeated source facts.

## Keys and integrity rules

- Every table has a primary key.
- Foreign keys protect academic structure and student activity relationships.
- Unique constraints/indexes prevent duplicate usernames/emails, student IDs, course codes, course-period enrolments, student-period grades, attendance records, fee-period records, and receipt numbers.
- Check constraints validate age, score ranges, semester/status values, academic-year format, grade points, fee amounts, and academic durations.
- `ON DELETE RESTRICT` protects referenced academic and finance records; `ON DELETE SET NULL` preserves records when optional people links are removed; dependent student activity uses `ON DELETE CASCADE` where appropriate.

## Advanced PostgreSQL objects

- Five reporting views are created in `sql/02_advanced_features.sql`.
- Multiple indexes support joins, lookups, period filters, and audit/report ordering.
- Functions calculate grade points, student GPA, and fee balance.
- Stored procedures create enrolments and record payments. The payment procedure locks the relevant fee row before checking and updating the amount paid.
- Triggers calculate grade outcome fields, validate course-semester consistency and course enrolment before saving grades/attendance, and audit changes to enrolment, attendance, grades, fees, and payments.
- `database.get_connection()` commits successful operations and rolls back failed operations. Fee payments run inside a single database transaction.

## ERD

See [`physical_model.png`](physical_model.png) and its editable Graphviz source [`physical_model.dot`](physical_model.dot).
