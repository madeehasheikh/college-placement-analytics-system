# College Placement Analytics & Management System (CPAMS)

An industry-standard, fully normalized database application and analytics dashboard designed to digitize and manage the college placement lifecycle. It integrates complex MySQL relational schemas (3NF) with a Python Streamlit analytics interface.

This project is tailored specifically for final-year Computer Science Engineering (CSE/ISE) students applying for placements at TCS, Infosys, Accenture, Capgemini, Cognizant, and product companies to demonstrate strong relational database design, SQL scripting, transactional safety, and data analysis.

---

## 🌟 Key Features
- **3NF Relational Database Design:** 10 core tables in MySQL with strict integrity constraints (`PRIMARY KEY`, `FOREIGN KEY`, `CHECK`, `UNIQUE`, `NOT NULL`, `AUTO_INCREMENT`).
- **Database Optimization:** Structured indexing on high-frequency search paths (CGPA, application statuses).
- **Business Logic Layer:** 
  - **Stored Procedures:** Live candidate eligibility filters (`sp_get_eligible_students`) and transactional offer acceptance workflow (`sp_record_placement_acceptance`).
  - **Views:** Consolidated summaries for student placement directories (`v_student_placement_summary`) and corporate hiring dashboards (`v_company_hiring_stats`).
  - **Triggers:** Automatic application state changes and data validation guards.
- **Python Seeding Engine:** Custom script that programmatically populates the database with realistic logs (**350 Students, 50 Companies, 150 Jobs, 950+ Applications, 600+ Interview Rounds, and 260+ Placement Offers**).
- **Streamlit Analytics Dashboard:** 
  - Real-time KPIs (Total Registered, Total Placed, Placement %, CTC Ranges).
  - Visualization of monthly recruitment trends, salary distributions, and department-wise recruitment rates.
  - Interactive student directory search and job eligibility matcher.
  - Administrative control to execute transactions from the UI.
  - Custom reports exportable as CSV.

---

## 📂 Project Directory Structure
```text
college-placement-system/
├── requirements.txt            # Python library dependencies
├── README.md                   # Installation & operations guide (This file)
├── database/
│   ├── schema.sql              # MySQL DDL (Tables, Indexes, Views, Procs, Triggers)
│   ├── seed_data.py            # Programmatic dataset generator & seeder
│   └── queries.sql             # Reference manual of DQL queries for interviews
├── app/
│   ├── main.py                 # Streamlit web application dashboard
│   └── db_helper.py            # Database pool manager & query execution helper
└── docs/
    ├── project_report.md       # Technical capstone design document (ERD, DFD, Normalization)
    └── interview_prep.md       # 90+ Placements Q&A prep guide & Resume bullet points
```

---

## ⚙️ Installation & Setup Guide

### 1. Prerequisites
- **Python 3.8+** installed.
- **MySQL Server (8.0+)** installed and running on your system.
- An IDE (VS Code, PyCharm) or terminal.

### 2. Configure Database Credentials (Optional)
If your local MySQL uses a custom port or has a root password, create a `.env` file in the project root directory:
```env
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=placement_analytics_db
```
*(If no `.env` is created, the system automatically defaults to standard settings: host `localhost`, user `root`, no password, database `placement_analytics_db`)*.

### 3. Install Dependencies
Open your terminal in the project directory and install the required Python packages:
```bash
pip install -r requirements.txt
```

### 4. Create and Seed Database
Run the Python seed script. This connects to your MySQL server, creates the `placement_analytics_db` database, loads the tables/views/procedures/triggers from `schema.sql`, and inserts the sample data:
```bash
python database/seed_data.py
```
*You should see a summary showing 10 departments, 350 students, 150 jobs, etc., successfully loaded!*

### 5. Launch the Dashboard
Run the Streamlit application to open the analytics portal in your browser:
```bash
streamlit run app/main.py
```
The dashboard will load on `http://localhost:8501`.

---

## 🖥️ Using the Dashboard

### 1. Executive Overview
Check macro-level KPIs (Placement Rate, Highest Package, Total Recruiters) and track hiring trends month-over-month.

### 2. Department & Skills
View branch-specific performance reports and identify which technical or analytical skills are in the highest demand among placed candidates.

### 3. Recruiter Insights
Track the top-recruiting companies, industry sector shares, and review the hiring volume averages.

### 4. Student Directory & Search
Search for individual students by name or ID. Click a student to expand their full academic history, possessed skills, logged certifications, and a detailed chronological list of their applications and interview rounds.

### 5. Eligibility Matcher & Admin (Stored Procedures)
- Select a job role and execute `sp_get_eligible_students` to instantly view qualifying candidates.
- View pending offers and commit a transaction using `sp_record_placement_acceptance` to experience transaction rollback safety in action.
- Export matching lists to CSV at any time!
