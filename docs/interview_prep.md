# College Placement Analytics & Management System (CPAMS)
## Interview Preparation & Viva Reference Guide

---

## 1. Professional Resume Description (3-4 Bullet Points)
*Copy and paste these bullet points directly into your Resume under the "Projects" section:*

- **College Placement Analytics & Management System | Python, MySQL, Pandas, Streamlit** (Month Year – Month Year)
  - Designed and implemented a robust, fully normalized relational database (up to 3NF) using **MySQL** with 10 core tables to manage student registrations, company profiles, job criteria, interview funnels, and job offers.
  - Implemented advanced SQL objects including **indexes** for search optimization, **views** for reporting layers, and transaction-wrapped **stored procedures** (e.g., automated cascade withdrawal of duplicate applications upon placement offer acceptance).
  - Developed a high-impact analytics dashboard using **Python, Pandas, and Streamlit** featuring visual reports for monthly recruitment trends, skill demands, and branch-specific placement ratios using **Matplotlib**.
  - Programmed a custom Python seed engine that generated and inserted **900+ application logs and 600+ interview rounds**, establishing strict transactional flow integrity.

---

## 2. 2-Minute Elevator Pitch (HR & Technical Opening)
*"Explain your project in 2 minutes."*

> "For my final-year project, I built the **College Placement Analytics & Management System**. The main objective was to create a robust database-driven solution to solve a real-world problem on our campus—managing placement records, tracking recruitment funnels, and performing data analysis to understand hiring trends.
>
> On the database layer, I designed a schema with 10 tables normalized up to **Third Normal Form (3NF)** in MySQL to eliminate anomalies. To showcase advanced database engineering, I created **indexes** for query optimization, **views** for corporate analytics, and **triggers** to automate status updates. I also wrote a **transactional stored procedure** to handle offer acceptances; when a student accepts an offer, the system automatically updates the student's status to 'Placed' and marks all their other active applications as 'Withdrawn' inside a safe rollback-protected transaction.
>
> On the frontend, I used **Python and Streamlit** to build a modern analytics dashboard. It pulls data in real-time using pandas, visualizing key performance indicators like placement percentages, average salary packages, monthly trends, and high-demand skills.
>
> In short, this project allowed me to combine database design, transaction safety, clean SQL coding, and visual analytics to create a system that can be deployed in any educational institution."

---

## 3. 50 SQL Interview Questions & Answers (Project-Based)

### Section A: Basic Queries & Filtering
1. **Q: Write a query to find all unique companies visiting campus.**
   - **A:** `SELECT DISTINCT company_name FROM companies;`
2. **Q: How do you list students who have a CGPA greater than 9.0?**
   - **A:** `SELECT student_id, first_name, last_name, cgpa FROM students WHERE cgpa > 9.00;`
3. **Q: How do you search for companies in the 'Consulting' industry?**
   - **A:** `SELECT company_name FROM companies WHERE industry = 'Consulting';`
4. **Q: Write a query using `LIKE` to find companies whose name contains 'Tata'.**
   - **A:** `SELECT company_name FROM companies WHERE company_name LIKE '%Tata%';`
5. **Q: Find all students who have between 1 and 3 active backlogs.**
   - **A:** `SELECT student_id, first_name, last_name FROM students WHERE active_backlogs BETWEEN 1 AND 3;`
6. **Q: List all job roles that offer a package between 10 LPA and 20 LPA.**
   - **A:** `SELECT job_title, package_lpa FROM job_roles WHERE package_lpa BETWEEN 10.00 AND 20.00;`
7. **Q: Find all students whose first name starts with 'A' and ends with 'a'.**
   - **A:** `SELECT first_name FROM students WHERE first_name LIKE 'A%a';`
8. **Q: Write a query to fetch the list of students graduating in 2026, sorted by CGPA in descending order.**
   - **A:** `SELECT student_id, first_name, last_name, cgpa FROM students WHERE graduation_year = 2026 ORDER BY cgpa DESC;`
9. **Q: How do you limit your student query results to just the top 10 rows?**
   - **A:** `SELECT * FROM students ORDER BY cgpa DESC LIMIT 10;`
10. **Q: Write a query to find jobs where the eligibility minimum CGPA is either 6.0, 7.0, or 8.0 using the `IN` operator.**
    - **A:** `SELECT job_title, eligibility_min_cgpa FROM job_roles WHERE eligibility_min_cgpa IN (6.00, 7.00, 8.00);`

### Section B: Aggregate Functions & Grouping
11. **Q: How many total students are registered in the database?**
    - **A:** `SELECT COUNT(*) AS total_students FROM students;`
12. **Q: Find the maximum package offered in our system.**
    - **A:** `SELECT MAX(package_offered) AS highest_package FROM placement_offers;`
13. **Q: Calculate the average package accepted by students.**
    - **A:** `SELECT AVG(package_offered) FROM placement_offers WHERE acceptance_status = 'Accepted';`
14. **Q: Find the total number of companies registered in each industry.**
    - **A:** `SELECT industry, COUNT(*) FROM companies GROUP BY industry;`
15. **Q: Find the department-wise student registration count.**
    - **A:** `SELECT dept_id, COUNT(*) FROM students GROUP BY dept_id;`
16. **Q: Display departments having more than 30 registered students.**
    - **A:** `SELECT dept_id, COUNT(*) FROM students GROUP BY dept_id HAVING COUNT(*) > 30;`
17. **Q: What is the purpose of the `HAVING` clause and how does it differ from `WHERE`?**
    - **A:** `WHERE` filters rows before any grouping is done. `HAVING` filters group summaries after `GROUP BY` is applied.
18. **Q: Find the highest and lowest CGPA per department.**
    - **A:** `SELECT dept_id, MAX(cgpa), MIN(cgpa) FROM students GROUP BY dept_id;`
19. **Q: Write a query to count how many open jobs exist for each company.**
    - **A:** `SELECT company_id, COUNT(*) FROM job_roles WHERE job_status = 'Open' GROUP BY company_id;`
20. **Q: Find companies that have posted more than 3 job roles.**
    - **A:** `SELECT company_id, COUNT(*) FROM job_roles GROUP BY company_id HAVING COUNT(*) > 3;`

### Section C: Relational Joins
21. **Q: List all placed students with their names and their hiring company names using an `INNER JOIN`.**
    - **A:** `SELECT CONCAT(s.first_name, ' ', s.last_name) AS student_name, c.company_name FROM students s INNER JOIN applications a ON s.student_id = a.student_id INNER JOIN job_roles j ON a.job_id = j.job_id INNER JOIN companies c ON j.company_id = c.company_id WHERE s.status = 'Placed';`
22. **Q: What is the difference between an `INNER JOIN` and a `LEFT JOIN`?**
    - **A:** `INNER JOIN` returns rows that have matching values in both tables. `LEFT JOIN` returns all rows from the left table and the matching rows from the right table; if no match, it returns `NULL` for the right table columns.
23. **Q: Write a query to list all students and their placement offers (if any) using a `LEFT JOIN`.**
    - **A:** `SELECT s.first_name, s.last_name, o.package_offered FROM students s LEFT JOIN applications a ON s.student_id = a.student_id LEFT JOIN placement_offers o ON a.application_id = o.application_id;`
24. **Q: Write a query using `RIGHT JOIN` to find jobs that did not receive any applications.**
    - **A:** `SELECT j.job_title, a.application_id FROM applications a RIGHT JOIN job_roles j ON a.job_id = j.job_id WHERE a.application_id IS NULL;`
25. **Q: Explain a `SELF JOIN` with an example from this project.**
    - **A:** A self-join is when a table is joined with itself. For example, to find students who share the exact same CGPA: `SELECT s1.first_name, s2.first_name, s1.cgpa FROM students s1 INNER JOIN students s2 ON s1.cgpa = s2.cgpa AND s1.student_id < s2.student_id;`
26. **Q: How do you join five tables in a single query? Write an example query showing student, department, job, company, and offer.**
    - **A:** Join them using consecutive `INNER JOIN` clauses matching primary key to foreign key paths (Refer to View 1 in `schema.sql`).
27. **Q: Write a query to find the list of skills possessed by student ID 1.**
    - **A:** `SELECT s.skill_name FROM skills s INNER JOIN student_skills ss ON s.skill_id = ss.skill_id WHERE ss.student_id = 1;`
28. **Q: Find the total number of applications submitted for each job title.**
    - **A:** `SELECT j.job_title, COUNT(a.application_id) FROM job_roles j LEFT JOIN applications a ON j.job_id = a.job_id GROUP BY j.job_title;`
29. **Q: Show the list of interview rounds scheduled for student 'Rahul Sharma'.**
    - **A:** Join `students`, `applications`, and `interview_rounds` filtering by student name.
30. **Q: Find the average package offered by 'Google' across all its job roles.**
    - **A:** `SELECT AVG(package_lpa) FROM job_roles j INNER JOIN companies c ON j.company_id = c.company_id WHERE c.company_name = 'Google';`

### Section D: Subqueries & Advanced SQL
31. **Q: Find students whose CGPA is greater than the average CGPA of all students.**
    - **A:** `SELECT first_name, last_name, cgpa FROM students WHERE cgpa > (SELECT AVG(cgpa) FROM students);`
32. **Q: What is a correlated subquery?**
    - **A:** A correlated subquery is a subquery that references columns of the outer query. It is evaluated once for each row processed by the outer query.
33. **Q: Write a correlated subquery to find students with a CGPA higher than the average CGPA of their department.**
    - **A:** `SELECT first_name, last_name, cgpa, dept_id FROM students s1 WHERE cgpa > (SELECT AVG(cgpa) FROM students s2 WHERE s2.dept_id = s1.dept_id);`
34. **Q: What is a View? Why is it useful?**
    - **A:** A View is a virtual table representing the result of a database query. It is useful for security (hiding sensitive columns), simplifying complex joins, and maintaining logical data isolation.
35. **Q: How do you query a View in SQL?**
    - **A:** Exactly like a normal table: `SELECT * FROM v_student_placement_summary;`
36. **Q: What is an Index? How does it improve performance?**
    - **A:** An index is a data structure (typically a B-Tree) that the database engine uses to locate rows quickly without scanning the entire table. It speeds up SELECT queries but slows down INSERT/UPDATE operations.
37. **Q: Write the command to create an index on the `cgpa` column of the `students` table.**
    - **A:** `CREATE INDEX idx_students_cgpa ON students(cgpa);`
38. **Q: What is a Stored Procedure?**
    - **A:** A stored procedure is a prepared SQL code block that you can save and reuse. It can accept parameters and execute complex logic.
39. **Q: How do you call the stored procedure `sp_get_eligible_students`?**
    - **A:** `CALL sp_get_eligible_students(5);`
40. **Q: What is a Trigger?**
    - **A:** A trigger is a named database object that is associated with a table, and that fires when a specified event (INSERT, UPDATE, or DELETE) occurs.
41. **Q: Explain how the trigger `trg_after_offer_insert` works in this system.**
    - **A:** When a row is inserted in `placement_offers`, the trigger fires and automatically runs an `UPDATE` statement on the corresponding `applications` row to change its status to `'Offered'`.
42. **Q: What is a Database Transaction?**
    - **A:** A transaction is a unit of work that contains one or more SQL statements. Transactions are executed in an all-or-nothing manner, ensuring database consistency.
43. **Q: Explain the ACID properties of transactions.**
    - **A:** Atomicity (all or nothing), Consistency (preserves integrity rules), Isolation (independent execution), Durability (permanent write).
44. **Q: How do you handle transactions in MySQL?**
    - **A:** Using `START TRANSACTION;` to begin, followed by SQL commands, then `COMMIT;` to save or `ROLLBACK;` to undo changes in case of error.
45. **Q: Write a query to find the department with the highest placement percentage.**
    - **A:** Select department stats, order by placement percentage descending, limit 1.
46. **Q: Write a query to find the second-highest package offered in the placements database.**
    - **A:** `SELECT DISTINCT package_offered FROM placement_offers ORDER BY package_offered DESC LIMIT 1 OFFSET 1;`
47. **Q: Write a query using `CASE WHEN` to classify packages into 'High', 'Medium', and 'Low'.**
    - **A:** `SELECT package_offered, CASE WHEN package_offered > 15 THEN 'High' WHEN package_offered BETWEEN 6 AND 15 THEN 'Medium' ELSE 'Low' END FROM placement_offers;`
48. **Q: How do you find students who have not applied to any job roles using a subquery?**
    - **A:** `SELECT student_id, first_name FROM students WHERE student_id NOT IN (SELECT DISTINCT student_id FROM applications);`
49. **Q: Find the names of companies that offer internships.**
    - **A:** `SELECT DISTINCT c.company_name FROM companies c INNER JOIN job_roles j ON c.company_id = j.company_id WHERE j.job_type = 'Internship';`
50. **Q: Write a query to count how many interviews have a status of 'Failed'.**
    - **A:** `SELECT COUNT(*) FROM interview_rounds WHERE round_status = 'Failed';`

---

## 4. 20 DBMS Interview Questions & Answers

1. **Q: What is a Database Management System (DBMS)?**
   - **A:** A software system that enables users to create, maintain, query, and manage database stores, acting as an interface between the database and application programs.
2. **Q: What is the main difference between SQL and NoSQL?**
   - **A:** SQL databases are relational, structured (schemas), and support ACID transactions. NoSQL databases are non-relational, distributed, flexible (document, key-value, graph, column), and support horizontal scaling.
3. **Q: Explain Primary, Foreign, and Unique Keys.**
   - **A:** Primary Key uniquely identifies a record and cannot be NULL. Unique Key uniquely identifies a record but can accept a single NULL. Foreign Key links to a primary/unique key in another table, enforcing referential integrity.
4. **Q: What are the different types of Joins in relational databases?**
   - **A:** Inner Join (matching rows in both), Left Join (all left, matched right), Right Join (all right, matched left), Full Outer Join (all rows if matched in either).
5. **Q: What is Referential Integrity?**
   - **A:** A database rule ensuring that relationships between tables remain consistent. A foreign key value must match an existing primary key value in the parent table, or be NULL.
6. **Q: Explain the difference between DDL, DML, DCL, and TCL.**
   - **A:** DDL (Data Definition: CREATE, DROP, ALTER), DML (Data Manipulation: INSERT, UPDATE, SELECT, DELETE), DCL (Data Control: GRANT, REVOKE), TCL (Transaction Control: COMMIT, ROLLBACK, SAVEPOINT).
7. **Q: Explain Database Normalization and its types.**
   - **A:** Normalization is the process of organizing data in a database to reduce redundancy and dependency. Types: 1NF (atomic columns), 2NF (no partial dependencies), 3NF (no transitive dependencies), BCNF.
8. **Q: What is a Denormalization anomaly?**
   - **A:** It is a structural flaw where data replication causes data inconsistency during INSERT (cannot add one without another), UPDATE (must update multiple rows), or DELETE (deleting a row deletes unrelated data).
9. **Q: What is a Transaction?**
   - **A:** A sequence of database operations executed as a single logical unit of work.
10. **Q: Explain the ACID Properties.**
    - **A:** Atomicity (complete execution or none), Consistency (valid states), Isolation (transactions don't interfere), Durability (permanent modifications).
11. **Q: What is database Concurrency Control?**
    - **A:** Managing simultaneous operations on a database to prevent conflicts and ensure data integrity (e.g., locking mechanisms, serialization).
12. **Q: What is a Deadlock in DBMS and how is it resolved?**
    - **A:** A situation where two or more transactions are waiting indefinitely for resources held by each other. Resolved by DBMS using deadlock detection algorithms and aborting one transaction.
13. **Q: What is database locking? Explain Shared vs. Exclusive Locks.**
    - **A:** A locking protocol to prevent concurrency anomalies. Shared Lock (S) allows multiple transactions to read a resource. Exclusive Lock (X) allows only one transaction to write/update a resource.
14. **Q: What is the difference between DELETE, TRUNCATE, and DROP?**
    - **A:** DELETE (DML: removes specified rows, logged, triggers fire, can rollback). TRUNCATE (DDL: removes all rows, not logged, fast, resets auto-increment, cannot rollback). DROP (DDL: removes table structure and data, cannot rollback).
15. **Q: What are views? Why do we use them?**
    - **A:** Views are virtual tables derived from base tables. Used to simplify query complexity, enforce security, and provide data abstraction.
16. **Q: What are triggers? When do they execute?**
    - **A:** Automations that fire automatically in response to DML operations (BEFORE/AFTER INSERT/UPDATE/DELETE).
17. **Q: What is the difference between a Stored Procedure and a Function?**
    - **A:** Procedures can return multiple values or none, take IN/OUT parameters, and run DML statements. Functions must return a single value, cannot modify database state, and can be called inside SELECT queries.
18. **Q: Explain the difference between Clustered and Non-Clustered Indexes.**
    - **A:** Clustered index defines the physical order of data storage (only one per table, usually PK). Non-Clustered index creates a separate index structure pointing to physical addresses (multiple allowed).
19. **Q: What is a functional dependency in database normalization?**
    - **A:** A relationship between attributes where the value of one attribute uniquely determines the value of another (denoted as A -> B).
20. **Q: What is the difference between database replication and database backup?**
    - **A:** Backup is a static copy of the database saved at a specific time. Replication is the process of copying data in real-time between servers to ensure high availability.

---

## 5. 20 Project Viva Questions & Answers

1. **Q: What is the main objective of this project?**
   - **A:** To manage student recruitment profiles and perform advanced placement analytics to help college cells understand trends.
2. **Q: Why did you choose MySQL for the database layer?**
   - **A:** Because it is an industry-standard, reliable relational database that supports structured schemas, ACID transaction compliance, views, triggers, and stored procedures.
3. **Q: How did you implement the dashboard?**
   - **A:** I used Streamlit for a fast, web-based dashboard and Python's Pandas and Matplotlib for data processing and charts.
4. **Q: What is the significance of the `sp_record_placement_acceptance` procedure?**
   - **A:** It encapsulates a business transaction in database code. It ensures that when a student accepts an offer, they are placed and other active applications are automatically withdrawn.
5. **Q: How does the trigger `trg_after_offer_insert` help?**
   - **A:** It automates status workflows. Instead of writing application status update queries in Python, the database handles this state update automatically.
6. **Q: How many students, companies, and jobs are in your seeded database?**
   - **A:** Over 300 students, 50 companies, 150 job roles, 800+ applications, 500+ interviews, and 250+ offers.
7. **Q: What are some check constraints you applied?**
   - **A:** CGPA must be between 0 and 10, gender must be M/F/O, and backlog counts must be non-negative.
8. **Q: How do you verify student eligibility in the system?**
   - **A:** In the DB helper, we query the job requirements (CGPA/backlogs) and call a stored procedure that checks these fields against students in real-time.
9. **Q: Explain the database normalization level of your system.**
   - **A:** Every table is normalized up to 3NF, eliminating redundant columns and transitivity.
10. **Q: Why did you create an index on student CGPA?**
    - **A:** Because CGPA is frequently filtered (`WHERE cgpa >= X`) in eligibility evaluations. Indexing avoids full table scans.
11. **Q: What happens if the database transaction in `sp_record_placement_acceptance` fails?**
    - **A:** The exit handler rolls back all changes, ensuring the database state remains consistent.
12. **Q: How do you import the data from MySQL to Streamlit?**
    - **A:** I use `mysql-connector-python` to query and return pandas DataFrames, which are loaded directly into Streamlit.
13. **Q: Can a student apply to the same job twice?**
    - **A:** No. Enforced by a unique composite constraint: `CONSTRAINT uq_student_job UNIQUE (student_id, job_id)`.
14. **Q: What happens to a student's interviews if they fail the Aptitude round?**
    - **A:** The python seed generator stops generating subsequent rounds (Technical, HR), simulating a real recruitment process.
15. **Q: How are skills linked to students?**
    - **A:** Through a bridge table `student_skills` to resolve the many-to-many relationship cleanly.
16. **Q: What is the purpose of `v_company_hiring_stats`?**
    - **A:** It provides corporate recruiters and placement officers an instant summary of hiring averages and CTC ranges.
17. **Q: How can we scale this system to support multiple colleges?**
    - **A:** By introducing a `colleges` table and adding a `college_id` foreign key to students, departments, and companies.
18. **Q: How do you prevent SQL injection in your Python code?**
    - **A:** By using parameterized queries (`%s` placeholders) instead of string formatting (`f-strings`) for SQL executions.
19. **Q: If a student opts out, can they receive an offer?**
    - **A:** No, because eligibility procedures exclude students whose status is not 'Active'.
20. **Q: What is one limitation of your project and how would you fix it?**
    - **A:** Currently, it runs on local MySQL credentials. For production, we would integrate cloud hosting (RDS) and implement JWT authentication for users.
