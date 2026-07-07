-- =========================================================================
-- SQL Queries: College Placement Analytics & Management System
-- Use these queries to test database integrity and fetch analytical reports
-- =========================================================================

USE placement_analytics_db;

-- ==========================================
-- 1. DATA MANIPULATION OPERATIONS (DML)
-- ==========================================

-- INSERT: Register a new student
INSERT INTO students (first_name, last_name, email, phone, gender, dob, dept_id, cgpa, tenth_percentage, twelfth_percentage, active_backlogs, total_backlogs, graduation_year, status)
VALUES ('Aarav', 'Singhania', 'aarav.singh@college.edu', '9123456780', 'M', '2004-05-15', 1, 8.75, 92.50, 89.00, 0, 0, 2026, 'Active');

-- UPDATE: Update a student's CGPA and active backlogs
UPDATE students
SET cgpa = 8.90, active_backlogs = 0
WHERE email = 'aarav.singh@college.edu';

-- DELETE: Remove a student (referential integrity check: cascade will delete skill associations)
DELETE FROM students
WHERE email = 'aarav.singh@college.edu';


-- ==========================================
-- 2. DATA RETRIEVAL CLAUSES (SELECT, DISTINCT, WHERE, LIKE, etc.)
-- ==========================================

-- DISTINCT: Find all unique industries recruiting on campus
SELECT DISTINCT industry 
FROM companies 
ORDER BY industry;

-- WHERE & LIKE: Find companies containing "Tata" or "Tech" in their name
SELECT company_name, industry, headquarters 
FROM companies 
WHERE company_name LIKE '%Tata%' OR company_name LIKE '%Tech%'
ORDER BY company_name;

-- BETWEEN & IN: Find students with CGPA between 8.0 and 9.0 in CSE or ISE departments
SELECT student_id, first_name, last_name, cgpa, dept_id
FROM students
WHERE (cgpa BETWEEN 8.00 AND 9.00)
  AND dept_id IN (SELECT dept_id FROM departments WHERE dept_code IN ('CSE', 'ISE'))
ORDER BY cgpa DESC;

-- LIMIT & ORDER BY: Top 5 highest CGPA students eligible for placement
SELECT student_id, first_name, last_name, cgpa, active_backlogs
FROM students
WHERE active_backlogs = 0
ORDER BY cgpa DESC
LIMIT 5;


-- ==========================================
-- 3. AGGREGATE FUNCTIONS & GROUPING (GROUP BY, HAVING)
-- ==========================================

-- Count, Avg, Min, Max: Department-wise CGPA statistics
SELECT 
    d.dept_code,
    COUNT(s.student_id) AS total_students,
    ROUND(AVG(s.cgpa), 2) AS average_cgpa,
    MIN(s.cgpa) AS lowest_cgpa,
    MAX(s.cgpa) AS highest_cgpa
FROM students s
INNER JOIN departments d ON s.dept_id = d.dept_id
GROUP BY d.dept_code
ORDER BY average_cgpa DESC;

-- GROUP BY with HAVING: Find companies offering average packages > 12 LPA, ordering by avg package
SELECT 
    c.company_name,
    COUNT(j.job_id) AS job_roles_offered,
    ROUND(AVG(j.package_lpa), 2) AS avg_package_lpa
FROM companies c
INNER JOIN job_roles j ON c.company_id = j.company_id
GROUP BY c.company_name
HAVING AVG(j.package_lpa) > 12.00
ORDER BY avg_package_lpa DESC;


-- ==========================================
-- 4. JOINS (INNER, LEFT, RIGHT, SELF)
-- ==========================================

-- INNER JOIN: List all students who cleared HR round and got a placement offer
SELECT 
    CONCAT(s.first_name, ' ', s.last_name) AS student_name,
    c.company_name,
    j.job_title,
    o.package_offered AS package_lpa,
    o.acceptance_status
FROM placement_offers o
INNER JOIN applications a ON o.application_id = a.application_id
INNER JOIN students s ON a.student_id = s.student_id
INNER JOIN job_roles j ON a.job_id = j.job_id
INNER JOIN companies c ON j.company_id = c.company_id
ORDER BY o.package_offered DESC;

-- LEFT JOIN: Show all students and their application count (even if they haven't applied to any job)
SELECT 
    s.student_id, 
    CONCAT(s.first_name, ' ', s.last_name) AS student_name,
    d.dept_code AS department,
    s.status AS placement_status,
    COUNT(a.application_id) AS total_applications
FROM students s
INNER JOIN departments d ON s.dept_id = d.dept_id
LEFT JOIN applications a ON s.student_id = a.student_id
GROUP BY s.student_id, s.first_name, s.last_name, d.dept_code, s.status
ORDER BY total_applications DESC;

-- RIGHT JOIN: Identify any job roles that have received zero applications
SELECT 
    c.company_name,
    j.job_title,
    j.package_lpa,
    a.application_id
FROM applications a
RIGHT JOIN job_roles j ON a.job_id = j.job_id
INNER JOIN companies c ON j.company_id = c.company_id
WHERE a.application_id IS NULL;

-- SELF JOIN: Find students of the same department who have the exact same CGPA (pairs)
-- (Helps show students with equal rankings)
SELECT 
    s1.dept_id,
    CONCAT(s1.first_name, ' ', s1.last_name) AS student_1,
    CONCAT(s2.first_name, ' ', s2.last_name) AS student_2,
    s1.cgpa
FROM students s1
INNER JOIN students s2 ON s1.dept_id = s2.dept_id AND s1.cgpa = s2.cgpa
WHERE s1.student_id < s2.student_id
ORDER BY s1.cgpa DESC, s1.dept_id;


-- ==========================================
-- 5. ADVANCED SQL (SUBQUERIES, CORRELATED SUBQUERIES, CTEs)
-- ==========================================

-- Subquery in WHERE: Find students who have applied to jobs with packages higher than the average package
SELECT DISTINCT 
    s.student_id,
    CONCAT(s.first_name, ' ', s.last_name) AS student_name,
    s.cgpa
FROM students s
INNER JOIN applications a ON s.student_id = a.student_id
INNER JOIN job_roles j ON a.job_id = j.job_id
WHERE j.package_lpa > (SELECT AVG(package_lpa) FROM job_roles);

-- Correlated Subquery: Find students whose CGPA is higher than the average CGPA of their respective departments
SELECT 
    s.student_id,
    CONCAT(s.first_name, ' ', s.last_name) AS student_name,
    d.dept_code AS department,
    s.cgpa
FROM students s
INNER JOIN departments d ON s.dept_id = d.dept_id
WHERE s.cgpa > (
    SELECT AVG(s2.cgpa) 
    FROM students s2 
    WHERE s2.dept_id = s.dept_id
)
ORDER BY d.dept_code, s.cgpa DESC;

-- Common Table Expression (CTE): Analyze placement statistics by package ranges
WITH PackageRanges AS (
    SELECT 
        offer_id,
        package_offered,
        CASE 
            WHEN package_offered < 5.00 THEN '3.6 - 5 LPA (Mass Recruiter)'
            WHEN package_offered BETWEEN 5.00 AND 12.00 THEN '5 - 12 LPA (Differential)'
            WHEN package_offered BETWEEN 12.00 AND 25.00 THEN '12 - 25 LPA (Product Tier 2)'
            ELSE '25+ LPA (Elite/Product Tier 1)'
        END AS package_tier
    FROM placement_offers
    WHERE acceptance_status = 'Accepted'
)
SELECT 
    package_tier,
    COUNT(offer_id) AS total_placements,
    ROUND(MIN(package_offered), 2) AS min_pkg,
    ROUND(MAX(package_offered), 2) AS max_pkg,
    ROUND(AVG(package_offered), 2) AS avg_pkg
FROM PackageRanges
GROUP BY package_tier
ORDER BY min_pkg ASC;


-- ==========================================
-- 6. VIEWS & STORED PROCEDURE EXECUTION
-- ==========================================

-- Select from View 1: Placed Students Overview
SELECT * FROM v_student_placement_summary LIMIT 10;

-- Select from View 2: Company Hiring Performance Analytics
SELECT * FROM v_company_hiring_stats ORDER BY offers_accepted DESC LIMIT 10;

-- Call Procedure 1: Find eligible students for a Job Role (e.g. SDE job ID = 15)
-- (Checks CGPA and Backlogs criteria in real-time)
CALL sp_get_eligible_students(15);

-- Call Procedure 2: Execute Offer Acceptance Transaction
-- (Marks offer accepted, updates student to 'Placed', and withdraws duplicate active apps)
-- We will pass a sample offer ID and read the return status message
SET @status_message = '';
CALL sp_record_placement_acceptance(1, @status_message);
SELECT @status_message AS transaction_result;


-- ==========================================
-- 7. ADVANCED DATA ANALYSIS / BUSINESS REPORTING
-- ==========================================

-- KPI Query: General Placement Funnel Metrics
SELECT 
    (SELECT COUNT(*) FROM students) AS registered_students,
    (SELECT COUNT(*) FROM students WHERE status = 'Placed') AS placed_students,
    ROUND((SELECT COUNT(*) FROM students WHERE status = 'Placed') / (SELECT COUNT(*) FROM students) * 100, 2) AS placement_percentage,
    (SELECT COUNT(DISTINCT company_id) FROM job_roles WHERE job_status = 'Open' OR job_status = 'Closed') AS companies_visited,
    (SELECT MAX(package_offered) FROM placement_offers WHERE acceptance_status = 'Accepted') AS highest_package_lpa,
    (SELECT ROUND(AVG(package_offered), 2) FROM placement_offers WHERE acceptance_status = 'Accepted') AS average_package_lpa;

-- Skill-wise Selection Analysis: Find the most in-demand technical skills for placed students
SELECT 
    sk.skill_name,
    COUNT(DISTINCT s.student_id) AS placed_students_count,
    ROUND(AVG(o.package_offered), 2) AS avg_placed_package
FROM skills sk
INNER JOIN student_skills ss ON sk.skill_id = ss.skill_id
INNER JOIN students s ON ss.student_id = s.student_id
INNER JOIN applications a ON s.student_id = a.student_id
INNER JOIN placement_offers o ON a.application_id = o.application_id
WHERE s.status = 'Placed' AND o.acceptance_status = 'Accepted'
GROUP BY sk.skill_id, sk.skill_name
ORDER BY placed_students_count DESC, avg_placed_package DESC;

-- Monthly Placement Trend
SELECT 
    DATE_FORMAT(offer_date, '%Y-%m') AS placement_month,
    COUNT(offer_id) AS offers_released,
    SUM(CASE WHEN acceptance_status = 'Accepted' THEN 1 ELSE 0 END) AS offers_accepted
FROM placement_offers
GROUP BY placement_month
ORDER BY placement_month;
