# Student Management System (OOP 1)
group:6 DIT 1102
names: mohamed ibrahim bangura 905006019
name:sulaiman caro kabba 905006330
name:samuel sesay 905006247
name:fredrick freeman 905006018
name:sahr james 905006469

A desktop Student Management System developed in Python using object-oriented programming principles and PyQt6. The application connects to PostgreSQL to store and manage university information.

## Project features

- User registration, login, password hashing, and administrator approval
- Role-based access for Admin, Registrar, Lecturer, and Student
- University settings and academic structure management
- Faculty, department, programme, and course management
- Student records and optional student-login linking
- Course enrolment by academic year and semester
- Attendance recording and summaries
- Grade entry, grade-point calculation, GPA reporting, and transcripts
- Student fee accounts, payments, receipts, and balances
- Dashboard, reports, notifications, and audit history

## Technologies

- Python 3.10 or later
- PyQt6
- PostgreSQL 14 or later
- psycopg2-binary
- bcrypt
- python-dotenv
- openpyxl

## Application architecture

The project is organized into separate modules:

- `ui/` — PyQt6 windows and screens
- `services/` — application rules, validation, and workflows
- `repositories/` — database queries and persistence operations
- `models/` — application data models
- `sql/` — PostgreSQL database creation, schema, sample data, and demonstration queries
- `tests/` — automated unit and source-contract tests
- `docs/` and `doc/` — design, setup, deployment, and testing documentation

The UI collects user input. Services apply validation and business rules. Repositories execute parameterized SQL through `psycopg2`. PostgreSQL stores the records and enforces database constraints.

## Installation (Windows)

1. Install Python 3.10 or later and PostgreSQL 14 or later.
2. Open this project folder in PyCharm or a terminal.
3. Create and activate a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

4. Install dependencies:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Database configuration

1. Create a PostgreSQL database. The supplied SQL setup documentation uses `student_management_system_db`.
2. Copy `.env.example` to `.env`.
3. Enter your local PostgreSQL connection details in `.env`.
4. Do not commit `.env` or publish real database passwords.
5. Initialize the database using the instructions in `doc/` and the SQL scripts in `sql/`.

The `.env` file is intentionally not included in this repository. `.env.example` is a template only.

## Run the application

With PostgreSQL running, the database configured, and the virtual environment active:

```powershell
python main.py
```

## Optional classroom demonstration account

The project includes `seed_demo.py` to create a demonstration administrator and basic sample academic structure. The README supplied with the database project lists the demo credentials. These are for classroom demonstration only. Change the password immediately after first login, and never use the demo account for real university records.

## Tests

Run the included tests from the project root:

```powershell
python -m unittest discover -s tests -v
```

Automated tests do not replace testing against a live PostgreSQL installation or checking the actual PyQt6 desktop application on the target computer.

## Sample input and output

See [`docs/SAMPLE_INPUT_AND_OUTPUT.md`](docs/SAMPLE_INPUT_AND_OUTPUT.md) for illustrative examples of registration, student records, course enrolment, attendance, grades, and fee payments. Values are examples; use screenshots and outputs captured from the running application as final evidence.

## Project evidence

The `docs/` directory contains the supplied architecture and database design material, test evidence, and supporting documentation. Screenshots in `docs/testing_evidence/` are evidence files supplied with the project archive.

## Important notes

- Use fictional data for demonstrations.
- Keep local credentials in `.env`, not in GitHub.
- The grade thresholds and grade-point values are demonstration policy and should not be presented as official university regulations unless approved by the institution.
- The project archive supplied for this submission did not include an OOP 1 group report PDF; add your final report separately if your lecturer requires it.

Digital Public Goods (DPG) Standard Alignment

The Student Management System was developed with consideration of the Digital Public Goods (DPG) Standard established by the Digital Public Goods Alliance (DPGA).

The project supports Sustainable Development Goal 4 (Quality Education) by helping educational institutions manage student records, course enrolment, attendance, grades and fee information through a digital platform.

### Alignment with the Nine DPG Indicators

| DPG Indicator | Project Contribution | Current Status |
|---|---|---|
| 1. SDG Relevance | Supports SDG 4 (Quality Education) by improving educational administration and academic record management. | Aligned |
| 2. Open Licensing | The project is released under the MIT License, allowing users to use, modify and distribute the software under its terms. | Aligned |
| 3. Clear Ownership | Project ownership, developer contributions and responsibility for maintaining the system are documented. | Aligned |
| 4. Platform Independence | Built with Python, PyQt6 and PostgreSQL, supporting deployment across different operating systems with the required dependencies. | Aligned |
| 5. Documentation | Includes project documentation, installation instructions, source-code organisation, database documentation and sample input/output. | Aligned |
| 6. Data Extraction | Provides mechanisms for retrieving and exporting database records in accessible formats such as CSV and SQL. | Aligned |
| 7. Privacy and Applicable Laws | Includes privacy and data-protection considerations, appropriate access controls and responsible handling of student information. | Aligned |
| 8. Standards and Best Practices | Uses object-oriented programming, structured database design, modular architecture and recognised software development practices. | Aligned |
| 9. Do No Harm | Incorporates safeguards for secure authentication, access control and responsible management of student information. | Aligned |

Contribution to Sustainable Development Goal 4

The project contributes to SDG 4 – Quality Education through:

Improved organisation of student academic records.

Efficient management of student enrolment and course information.

Attendance and academic performance monitoring.

Better management of grades and fee records.

Support for more efficient educational administration.

Privacy, Security and Responsible Use

The system handles student information and therefore requires responsible data management. Important safeguards include:

Secure password storage using password hashing.

User authentication and role-based access control.

Protection against unauthorised access to student records.

Secure database connection configuration.

Avoiding the publication of real student information.

Appropriate data backup and retention procedures.

### Current DPG Alignment Status

The Student Management System has been developed with consideration of all nine indicators of the Digital Public Goods Standard. It supports SDG 4 (Quality Education), uses the MIT open-source licence, provides technical documentation and applies responsible software development, data management and security practices.

The project demonstrates a commitment to openness, accessibility, privacy, security and responsible technology development.

**Note:** This is the project's self-assessment of its alignment with the DPG Standard. It does not constitute official recognition or certification as a Digital Public Good.

### References

- Digital Public Goods Alliance – [Digital Public Goods Standard](https://digitalpublicgoods.net/standard/)
- Digital Public Goods Alliance – [Digital Public Goods](https://digitalpublicgoods.net/)
