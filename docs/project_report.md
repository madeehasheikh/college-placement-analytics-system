# College Placement Analytics & Management System (CPAMS)
## Technical Project Report & Database Engineering Design
**Academic Scope:** Final-Year Computer Science Engineering Capstone Project  
**Focus Areas:** Relational Database Management Systems (RDBMS), Normalization, Data Warehousing, SQL Optimization, Data Analytics

---

## 1. System Abstract & Overview
The **College Placement Analytics & Management System (CPAMS)** is an enterprise-grade, database-driven application designed to digitize, manage, and analyze the campus recruitment lifecycle. 

Traditionally, placement cell operations are marred by fragmented Excel files, leading to data inconsistency, lack of transactional safety (e.g., students accepting multiple offers while others remain unplaced), and zero real-time insights. 

CPAMS addresses this by implementing:
- A fully normalized, robust, transactional relational database (MySQL 8.0+).
- Advanced database business logic (stored procedures, triggers, indexes, and views).
- An interactive Python-Streamlit analytics dashboard providing real-time KPI metrics, recruitment funnel visualizations, branch-wise performance reports, and student profile evaluation portals.

---

## 2. Relational Database Design (Entity-Relationship Model)

Below is the structured Entity-Relationship Diagram (ERD) defining entities, keys, and operational cardinalities:

```mermaid
erDiagram
    DEPARTMENTS ||--o{ STUDENTS : "enrolls (1:N)"
    STUDENTS ||--o{ CERTIFICATIONS : "obtains (1:N)"
    STUDENTS ||--o{ STUDENT_SKILLS : "possesses (M:N)"
    SKILLS ||--o{ STUDENT_SKILLS : "listed_in (M:N)"
    COMPANIES ||--o{ JOB_ROLES : "publishes (1:N)"
    STUDENTS ||--o{ APPLICATIONS : "submits (1:N)"
    JOB_ROLES ||--o{ APPLICATIONS : "receives (1:N)"
    APPLICATIONS ||--o{ INTERVIEW_ROUNDS : "undergoes (1:N)"
    APPLICATIONS ||--o{ PLACEMENT_OFFERS : "results_in (1:1)"
```

### Key Relationships & Constraints
- **Many-to-Many (`M:N`)**: Students can possess multiple skills, and a single skill can be shared by multiple students. This is resolved via the bridge table `student_skills(student_id, skill_id)`.
- **One-to-One (`1:1`)**: An application results in at most one placement offer. This is enforced by placing a `UNIQUE` constraint on the `application_id` column in the `placement_offers` table.
- **Referential Integrity constraints**: Foreign keys use `ON DELETE CASCADE` where child records must not exist without parents (e.g., `student_skills`, `certifications`, `applications`), and `ON DELETE RESTRICT` for reference data like `departments` to prevent accidental loss of student cohorts.

---

## 3. Database Normalization Analysis
To ensure optimal performance and eliminate insertion, update, and deletion anomalies, the CPAMS schema was designed under strict **Third Normal Form (3NF)** rules.

### First Normal Form (1NF)
- **Rules**: Attributes must be atomic (no multi-valued attributes), and each row must have a unique identifier.
- **CPAMS Enforcement**: 
  - Skills and certifications are not stored as comma-separated text lists in the `students` table. Multi-valued skills are separated into a child table `student_skills`.
  - Student names are split into `first_name` and `last_name`.

### Second Normal Form (2NF)
- **Rules**: Must be in 1NF, and all non-key attributes must be fully functionally dependent on the entire primary key (no partial dependencies).
- **CPAMS Enforcement**: 
  - In the composite bridge table `student_skills (student_id, skill_id)`, there are no descriptive fields that depend on only one part of the key. If we stored `skill_category` in this table, it would be a partial dependency (as category depends only on `skill_id`). Hence, `category` is placed correctly in the `skills` table.

### Third Normal Form (3NF)
- **Rules**: Must be in 2NF, and no non-key attribute can have a transitive dependency on the primary key via another non-key attribute (no non-key attribute determines another non-key attribute).
- **CPAMS Enforcement**:
  - In `job_roles`, the `company_name` or `headquarters` is not stored, because they depend on `company_id`, which in turn depends on `job_id` (a transitive dependency: `job_id -> company_id -> company_name`). By separating companies into `companies` and referencing `company_id` as a foreign key, transitive dependency is eliminated.
  - In `students`, we store `dept_id` instead of `dept_name` and `dept_code` to prevent the transitive dependency `student_id -> dept_id -> dept_code`.

---

## 4. System Data Flow Diagrams (DFDs)

### Level 0: Context Diagram
Representing the interface between CPAMS and external actors.

```mermaid
graph TD
    Student((Student)) -->|Registers & Applies| CPAMS[College Placement System]
    Recruiter((Recruiter)) -->|Publishes Jobs & Conducts Interviews| CPAMS
    Admin((Placement Officer)) -->|Manages Offers & Views Reports| CPAMS
    CPAMS -->|Alerts & Placement Statistics| Admin
    CPAMS -->|Shortlists & Interview Schedules| Student
    CPAMS -->|Eligible Student Profiles| Recruiter
```

### Level 1: Data Flow Diagram
Representing internal processes, data stores, and data flows.

```mermaid
graph TD
    %% Actors
    S((Student))
    R((Recruiter))
    PO((Placement Officer))

    %% Processes
    P1[1. Student Profile Registration]
    P2[2. Job Posting Management]
    P3[3. Eligibility Evaluation]
    P4[4. Interview Scheduling & Funneling]
    P5[5. Offer Processing & Acceptance]
    P6[6. Analytics & KPI Reporting]

    %% Data Stores
    D1[(DB: Students & Skills)]
    D2[(DB: Companies & Jobs)]
    D3[(DB: Applications & Interviews)]
    D4[(DB: Offers)]

    %% Flow lines
    S -->|Submit Details| P1
    P1 -->|Write Record| D1
    
    R -->|Post Job Requirements| P2
    P2 -->|Write Job| D2
    
    D1 & D2 --> P3
    P3 -->|Evaluate Matches| PO
    
    PO -->|Shortlist Candidates| P4
    P4 -->|Update Status| D3
    D3 -->|Schedule Interview| S
    
    D3 -->|Interview Clear| P5
    P5 -->|Generate Offer| D4
    D4 -->|Approve/Accept Offer| S
    
    D1 & D2 & D3 & D4 --> P6
    P6 -->|Display Performance Dashboard| PO
```

---

## 5. System Logic Flowcharts

### Student Application & Recruitment Funnel Flowchart
This flowchart defines how applications progress through interview rounds and trigger transactional updates.

```mermaid
flowchart TD
    Start([Student Applies to Job]) --> Step1{Meets CGPA & Backlog Criteria?}
    Step1 -- No --> Reject[Application Rejected Immediately]
    Step1 -- Yes --> Round1[Shortlisted for Round 1: Aptitude]
    
    Round1 --> R1Check{Cleared Round 1?}
    R1Check -- No --> FailR1[Mark Round Failed & Application Rejected]
    R1Check -- Yes --> Round2[Proceed to Round 2: Technical]
    
    Round2 --> R2Check{Cleared Round 2?}
    R2Check -- No --> FailR2[Mark Round Failed & Application Rejected]
    R2Check -- Yes --> Round3[Proceed to Round 3: HR]
    
    Round3 --> R3Check{Cleared Round 3?}
    R3Check -- No --> FailR3[Mark Round Failed & Application Rejected]
    R3Check -- Yes --> OfferGen[Generate Placement Offer in DB]
    
    OfferGen --> TriggerActive[Trigger: trg_after_offer_insert runs]
    TriggerActive --> UpdateApp[Update Application Status to 'Offered']
    UpdateApp --> AdminAccept{Student Accepts Offer?}
    
    AdminAccept -- No --> RejectOffer[Update Acceptance to 'Rejected']
    AdminAccept -- Yes --> CallProc[Execute Stored Proc: sp_record_placement_acceptance]
    
    CallProc --> DBTransaction[MySQL Database Transaction Starts]
    DBTransaction --> Op1[Update Offer status to 'Accepted']
    Op1 --> Op2[Update Student status to 'Placed']
    Op2 --> Op3[Update other Active Applications of Student to 'Withdrawn']
    Op3 --> Commit[Commit Changes to Database]
    Commit --> End([Process Completed Successfully])
```

---

## 6. Detailed Database Component Documentation

### 6.1 Database Indexes (Query Optimization)
We create indexes to accelerate common search paths:
- `idx_students_cgpa` on `students(cgpa)`: Crucial for evaluating candidates against cutoff criteria in real-time.
- `idx_applications_status` on `applications(application_status)`: Speeds up counting placed/unplaced/shortlisted applicants.
- `idx_students_status` on `students(status)`: Speeds up student profile searches.

### 6.2 Database Views (Reporting Layer)
- **`v_student_placement_summary`**: Merges data from five tables to display a clean registry of placed students, their branches, hiring companies, and packages. This view separates analytical queries from active student record writing operations.
- **`v_company_hiring_stats`**: Aggregates hiring metrics per recruiter in real-time, computing the average, highest, and lowest package offered, and total accepted candidates.

### 6.3 Stored Procedures (Encapsulated Business Logic)
- **`sp_get_eligible_students`**: Input is a Job ID. It automatically queries the job eligibility requirements and prints out the list of matching candidates who are actively looking for placements.
- **`sp_record_placement_acceptance`**: Input is an Offer ID. It manages student placement validation. It encapsulates a relational transaction: updates the offer status, updates student status to `'Placed'`, and automatically cancels all other active applications of the student to keep the candidate pool clean.

### 6.4 Database Triggers (Event-Driven Automation)
- **`trg_after_offer_insert`**: Automates state transitions. Whenever a recruiter inserts a placement offer, this trigger fires and updates the application's status to `'Offered'` instantly.
- **`trg_check_cgpa_update`**: Validation guard. If a user tries to modify a student's CGPA to an invalid value (e.g., negative or greater than 10), it throws an error signal to rollback the transaction.
