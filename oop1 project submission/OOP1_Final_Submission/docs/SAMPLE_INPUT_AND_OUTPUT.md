# Sample Input and Output

The following are illustrative classroom examples based on the application modules and the fields described in the project documentation. They are not a substitute for screenshots or live results from the running application. Generated IDs, receipt numbers, and exact validation messages may vary.

## 1. User registration

**Illustrative input**

| Field | Example |
|---|---|
| Full name | Amina Kamara |
| Username | amina.kamara |
| Email | amina@example.org |
| Password | DemoPassword123! |

**Expected workflow:** The registration request is saved for administrator review/role approval. The account's ability to log in depends on the approval and role configuration.

## 2. Student record

**Illustrative input**

| Field | Example |
|---|---|
| Student name | Amina Kamara |
| Gender | Female |
| Programme | BSc Computer Science |
| Level | Year 1 |
| Guardian | Mary Kamara |
| Address | Freetown, Sierra Leone |

**Expected output:** The student record is saved and becomes available in the student listing/search screen. The student ID is assigned according to the application's configured ID-generation behaviour.

## 3. Course

**Illustrative input**

| Field | Example |
|---|---|
| Course code | CSC101 |
| Course title | Introduction to Computing |
| Credit hours | 3 |
| Semester | Semester 1 |

**Expected output:** The course is saved and appears in the course listing, subject to the selected programme and lecturer configuration.

## 4. Course enrolment

**Illustrative input**

| Field | Example |
|---|---|
| Student | Amina Kamara |
| Course | CSC101 |
| Academic year | 2026/2027 |
| Semester | Semester 1 |

**Expected output:** An enrolment record connects the student and course for the selected academic period.

## 5. Attendance

**Illustrative input**

| Field | Example |
|---|---|
| Student | Amina Kamara |
| Course | CSC101 |
| Attendance status | Present |
| Date | 14 October 2026 |

**Expected output:** The attendance entry is stored and can be included in attendance summaries.

## 6. Grade entry

**Illustrative input**

| Field | Example |
|---|---:|
| Continuous assessment | 32/40 |
| Examination | 48/60 |

**Illustrative calculation:** 32 + 48 = 80/100. The displayed letter grade and grade point are determined by the grading rules configured in the project. The project's grade thresholds are demonstration policy, not an official university regulation.

## 7. Fee payment

**Illustrative input**

| Field | Example |
|---|---:|
| Fee amount due | 1,000.00 |
| Payment amount | 400.00 |

**Illustrative calculation:** Outstanding balance = 1,000.00 − 400.00 = 600.00. The application/database calculates the fee balance and payment status, and records payment/receipt information.

## 8. Validation

Try submitting incomplete or out-of-range values in the relevant forms. The application services and database constraints are intended to reject invalid input. Record the exact message shown by your running application when taking screenshots for the report.

> Use fictional names and contact details in demonstrations. Replace these examples with actual screenshots from your own running application before final submission where required.
