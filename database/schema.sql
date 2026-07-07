-- ==========================================
-- Database Schema: College Placement Analytics & Management System
-- Database Engine: MySQL 8.0+
-- Author: Computer Science Engineering Student
-- ==========================================

CREATE DATABASE IF NOT EXISTS placement_analytics_db;
USE placement_analytics_db;

-- ==========================================
-- DROP TABLES (Order ensures referential integrity is respected)
-- ==========================================
DROP TRIGGER IF EXISTS trg_after_offer_insert;
DROP TRIGGER IF EXISTS trg_check_cgpa_update;

DROP PROCEDURE IF EXISTS sp_get_eligible_students;
DROP PROCEDURE IF EXISTS sp_record_placement_acceptance;

DROP VIEW IF EXISTS v_student_placement_summary;
DROP VIEW IF EXISTS v_company_hiring_stats;

DROP TABLE IF EXISTS placement_offers;
DROP TABLE IF EXISTS interview_rounds;
DROP TABLE IF EXISTS applications;
DROP TABLE IF EXISTS job_roles;
DROP TABLE IF EXISTS companies;
DROP TABLE IF EXISTS certifications;
DROP TABLE IF EXISTS student_skills;
DROP TABLE IF EXISTS skills;
DROP TABLE IF EXISTS students;
DROP TABLE IF EXISTS departments;

-- ==========================================
-- CREATE TABLES (3NF Relational Structure)
-- ==========================================

-- 1. Departments Table
CREATE TABLE departments (
    dept_id INT AUTO_INCREMENT,
    dept_name VARCHAR(100) NOT NULL,
    dept_code VARCHAR(10) NOT NULL,
    CONSTRAINT pk_departments PRIMARY KEY (dept_id),
    CONSTRAINT uq_dept_name UNIQUE (dept_name),
    CONSTRAINT uq_dept_code UNIQUE (dept_code)
) ENGINE=InnoDB;

-- 2. Students Table
CREATE TABLE students (
    student_id INT AUTO_INCREMENT,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    email VARCHAR(100) NOT NULL,
    phone VARCHAR(15) NOT NULL,
    gender CHAR(1) NOT NULL,
    dob DATE NOT NULL,
    dept_id INT NOT NULL,
    cgpa DECIMAL(4,2) NOT NULL,
    tenth_percentage DECIMAL(5,2) NOT NULL,
    twelfth_percentage DECIMAL(5,2) NOT NULL,
    active_backlogs INT NOT NULL DEFAULT 0,
    total_backlogs INT NOT NULL DEFAULT 0,
    graduation_year INT NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'Active',
    CONSTRAINT pk_students PRIMARY KEY (student_id),
    CONSTRAINT fk_students_dept FOREIGN KEY (dept_id) REFERENCES departments(dept_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT uq_student_email UNIQUE (email),
    CONSTRAINT uq_student_phone UNIQUE (phone),
    CONSTRAINT chk_student_gender CHECK (gender IN ('M', 'F', 'O')),
    CONSTRAINT chk_student_cgpa CHECK (cgpa >= 0.00 AND cgpa <= 10.00),
    CONSTRAINT chk_student_tenth CHECK (tenth_percentage >= 0.00 AND tenth_percentage <= 100.00),
    CONSTRAINT chk_student_twelfth CHECK (twelfth_percentage >= 0.00 AND twelfth_percentage <= 100.00),
    CONSTRAINT chk_student_active_backlogs CHECK (active_backlogs >= 0),
    CONSTRAINT chk_student_total_backlogs CHECK (total_backlogs >= active_backlogs),
    CONSTRAINT chk_student_status CHECK (status IN ('Active', 'Placed', 'Opted Out'))
) ENGINE=InnoDB;

-- 3. Skills Table
CREATE TABLE skills (
    skill_id INT AUTO_INCREMENT,
    skill_name VARCHAR(50) NOT NULL,
    category VARCHAR(30) NOT NULL,
    CONSTRAINT pk_skills PRIMARY KEY (skill_id),
    CONSTRAINT uq_skill_name UNIQUE (skill_name),
    CONSTRAINT chk_skill_category CHECK (category IN ('Technical', 'Soft Skill', 'Analytical'))
) ENGINE=InnoDB;

-- 4. Student Skills (Many-to-Many Bridge Table)
CREATE TABLE student_skills (
    student_id INT NOT NULL,
    skill_id INT NOT NULL,
    CONSTRAINT pk_student_skills PRIMARY KEY (student_id, skill_id),
    CONSTRAINT fk_student_skills_student FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
    CONSTRAINT fk_student_skills_skill FOREIGN KEY (skill_id) REFERENCES skills(skill_id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- 5. Certifications Table (One-to-Many from Students)
CREATE TABLE certifications (
    cert_id INT AUTO_INCREMENT,
    student_id INT NOT NULL,
    cert_name VARCHAR(100) NOT NULL,
    issuing_authority VARCHAR(100) NOT NULL,
    issue_date DATE NOT NULL,
    expiry_date DATE NULL,
    credential_id VARCHAR(100) NULL,
    CONSTRAINT pk_certifications PRIMARY KEY (cert_id),
    CONSTRAINT fk_certifications_student FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
) ENGINE=InnoDB;

-- 6. Companies Table
CREATE TABLE companies (
    company_id INT AUTO_INCREMENT,
    company_name VARCHAR(100) NOT NULL,
    industry VARCHAR(50) NOT NULL,
    website VARCHAR(100) NULL,
    contact_email VARCHAR(100) NOT NULL,
    contact_phone VARCHAR(15) NOT NULL,
    headquarters VARCHAR(100) NULL,
    CONSTRAINT pk_companies PRIMARY KEY (company_id),
    CONSTRAINT uq_company_name UNIQUE (company_name)
) ENGINE=InnoDB;

-- 7. Job Roles Table (One-to-Many from Companies)
CREATE TABLE job_roles (
    job_id INT AUTO_INCREMENT,
    company_id INT NOT NULL,
    job_title VARCHAR(100) NOT NULL,
    job_description TEXT NULL,
    job_type VARCHAR(20) NOT NULL,
    package_lpa DECIMAL(5,2) NOT NULL,
    eligibility_min_cgpa DECIMAL(4,2) NOT NULL DEFAULT 6.00,
    eligibility_max_backlogs INT NOT NULL DEFAULT 0,
    job_status VARCHAR(15) NOT NULL DEFAULT 'Open',
    CONSTRAINT pk_job_roles PRIMARY KEY (job_id),
    CONSTRAINT fk_job_roles_company FOREIGN KEY (company_id) REFERENCES companies(company_id) ON DELETE CASCADE,
    CONSTRAINT chk_job_type CHECK (job_type IN ('Full-time', 'Internship', 'Contract')),
    CONSTRAINT chk_job_package CHECK (package_lpa > 0.00),
    CONSTRAINT chk_job_min_cgpa CHECK (eligibility_min_cgpa >= 0.00 AND eligibility_min_cgpa <= 10.00),
    CONSTRAINT chk_job_max_backlogs CHECK (eligibility_max_backlogs >= 0),
    CONSTRAINT chk_job_status CHECK (job_status IN ('Open', 'Closed'))
) ENGINE=InnoDB;

-- 8. Applications Table (Student applies to a Job Role)
CREATE TABLE applications (
    application_id INT AUTO_INCREMENT,
    student_id INT NOT NULL,
    job_id INT NOT NULL,
    application_date DATE NOT NULL,
    application_status VARCHAR(20) NOT NULL DEFAULT 'Applied',
    CONSTRAINT pk_applications PRIMARY KEY (application_id),
    CONSTRAINT fk_applications_student FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
    CONSTRAINT fk_applications_job FOREIGN KEY (job_id) REFERENCES job_roles(job_id) ON DELETE CASCADE,
    CONSTRAINT uq_student_job UNIQUE (student_id, job_id), -- Prevents duplicate applications
    CONSTRAINT chk_app_status CHECK (application_status IN ('Applied', 'Shortlisted', 'Rejected', 'Offered', 'Withdrawn'))
) ENGINE=InnoDB;

-- 9. Interview Rounds Table (One-to-Many from Applications)
CREATE TABLE interview_rounds (
    round_id INT AUTO_INCREMENT,
    application_id INT NOT NULL,
    round_number INT NOT NULL,
    round_name VARCHAR(30) NOT NULL,
    round_date DATE NOT NULL,
    round_status VARCHAR(20) NOT NULL DEFAULT 'Scheduled',
    feedback TEXT NULL,
    CONSTRAINT pk_interview_rounds PRIMARY KEY (round_id),
    CONSTRAINT fk_interview_rounds_app FOREIGN KEY (application_id) REFERENCES applications(application_id) ON DELETE CASCADE,
    CONSTRAINT chk_round_number CHECK (round_number > 0),
    CONSTRAINT chk_round_name CHECK (round_name IN ('Aptitude', 'Technical', 'HR', 'Group Discussion', 'Managerial')),
    CONSTRAINT chk_round_status CHECK (round_status IN ('Scheduled', 'Cleared', 'Failed'))
) ENGINE=InnoDB;

-- 10. Placement Offers Table (One-to-One from Applications)
CREATE TABLE placement_offers (
    offer_id INT AUTO_INCREMENT,
    application_id INT NOT NULL,
    package_offered DECIMAL(5,2) NOT NULL,
    joining_date DATE NOT NULL,
    acceptance_status VARCHAR(20) NOT NULL DEFAULT 'Pending',
    offer_date DATE NOT NULL,
    offer_letter_url VARCHAR(255) NULL,
    CONSTRAINT pk_placement_offers PRIMARY KEY (offer_id),
    CONSTRAINT fk_placement_offers_app FOREIGN KEY (application_id) REFERENCES applications(application_id) ON DELETE CASCADE,
    CONSTRAINT uq_offer_application UNIQUE (application_id), -- Enforces 1:1 relationship with application
    CONSTRAINT chk_offer_package CHECK (package_offered > 0.00),
    CONSTRAINT chk_offer_acceptance CHECK (acceptance_status IN ('Pending', 'Accepted', 'Rejected'))
) ENGINE=InnoDB;


-- ==========================================
-- CREATE INDEXES (Performance Optimization)
-- ==========================================
CREATE INDEX idx_students_cgpa ON students(cgpa);
CREATE INDEX idx_students_dept ON students(dept_id);
CREATE INDEX idx_students_status ON students(status);
CREATE INDEX idx_job_roles_company ON job_roles(company_id);
CREATE INDEX idx_applications_student ON applications(student_id);
CREATE INDEX idx_applications_status ON applications(application_status);
CREATE INDEX idx_interview_status ON interview_rounds(round_status);


-- ==========================================
-- CREATE VIEWS (Reporting & Security)
-- ==========================================

-- View 1: Placed Students Detail Summary
CREATE OR REPLACE VIEW v_student_placement_summary AS
SELECT 
    s.student_id,
    CONCAT(s.first_name, ' ', s.last_name) AS student_name,
    s.email AS student_email,
    d.dept_code AS department,
    s.cgpa,
    c.company_name,
    j.job_title,
    j.job_type,
    o.package_offered AS package_lpa,
    o.offer_date,
    o.acceptance_status
FROM placement_offers o
INNER JOIN applications a ON o.application_id = a.application_id
INNER JOIN students s ON a.student_id = s.student_id
INNER JOIN departments d ON s.dept_id = d.dept_id
INNER JOIN job_roles j ON a.job_id = j.job_id
INNER JOIN companies c ON j.company_id = c.company_id
WHERE o.acceptance_status = 'Accepted' OR o.acceptance_status = 'Pending';

-- View 2: Company Hiring Performance Statistics
CREATE OR REPLACE VIEW v_company_hiring_stats AS
SELECT 
    c.company_name,
    c.industry,
    COUNT(o.offer_id) AS offers_released,
    SUM(CASE WHEN o.acceptance_status = 'Accepted' THEN 1 ELSE 0 END) AS offers_accepted,
    MIN(o.package_offered) AS min_package_lpa,
    MAX(o.package_offered) AS max_package_lpa,
    ROUND(AVG(o.package_offered), 2) AS avg_package_lpa
FROM companies c
INNER JOIN job_roles j ON c.company_id = j.company_id
INNER JOIN applications a ON j.job_id = a.job_id
INNER JOIN placement_offers o ON a.application_id = o.application_id
GROUP BY c.company_id, c.company_name, c.industry;


-- ==========================================
-- CREATE STORED PROCEDURES (Business Logic)
-- ==========================================

-- Procedure 1: Retrieve students eligible for a specific job based on job criteria
DELIMITER //
CREATE PROCEDURE sp_get_eligible_students(IN p_job_id INT)
BEGIN
    DECLARE v_min_cgpa DECIMAL(4,2);
    DECLARE v_max_backlogs INT;
    
    -- Fetch criteria from job_roles
    SELECT eligibility_min_cgpa, eligibility_max_backlogs
    INTO v_min_cgpa, v_max_backlogs
    FROM job_roles
    WHERE job_id = p_job_id;
    
    -- Select matching students who are Active
    SELECT 
        s.student_id,
        CONCAT(s.first_name, ' ', s.last_name) AS student_name,
        d.dept_code AS department,
        s.cgpa,
        s.active_backlogs
    FROM students s
    INNER JOIN departments d ON s.dept_id = d.dept_id
    WHERE s.cgpa >= v_min_cgpa
      AND s.active_backlogs <= v_max_backlogs
      AND s.status = 'Active'
    ORDER BY s.cgpa DESC;
END //
DELIMITER ;

-- Procedure 2: Record placement acceptance (Transaction demonstration)
DELIMITER //
CREATE PROCEDURE sp_record_placement_acceptance(
    IN p_offer_id INT,
    OUT p_status_msg VARCHAR(100)
)
proc_label: BEGIN
    DECLARE v_app_id INT;
    DECLARE v_student_id INT;
    DECLARE v_offer_exists INT;
    
    -- Error Handling
    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        SET p_status_msg = 'Transaction Failed: Database Exception Occurred. Changes rolled back.';
    END;

    -- Start Transaction
    START TRANSACTION;
    
    -- Check if offer exists
    SELECT COUNT(*), application_id INTO v_offer_exists, v_app_id
    FROM placement_offers
    WHERE offer_id = p_offer_id
    GROUP BY application_id;
    
    IF v_offer_exists IS NULL OR v_offer_exists = 0 THEN
        SET p_status_msg = 'Error: Offer ID does not exist.';
        ROLLBACK;
        LEAVE proc_label;
    END IF;
    
    -- Find student from application
    SELECT student_id INTO v_student_id
    FROM applications
    WHERE application_id = v_app_id;
    
    -- 1. Update the offer acceptance status to 'Accepted'
    UPDATE placement_offers
    SET acceptance_status = 'Accepted'
    WHERE offer_id = p_offer_id;
    
    -- 2. Update Student status to 'Placed'
    UPDATE students
    SET status = 'Placed'
    WHERE student_id = v_student_id;
    
    -- 3. Mark other active applications of this student as 'Withdrawn'
    UPDATE applications
    SET application_status = 'Withdrawn'
    WHERE student_id = v_student_id
      AND application_id <> v_app_id
      AND application_status NOT IN ('Rejected', 'Offered');
      
    COMMIT;
    SET p_status_msg = 'Success: Offer accepted and student status updated. All other active applications withdrawn.';
END //
DELIMITER ;


-- ==========================================
-- CREATE TRIGGERS (Automating Workflows)
-- ==========================================

-- Trigger 1: Auto-update application status to 'Offered' when an offer is generated
DELIMITER //
CREATE TRIGGER trg_after_offer_insert
AFTER INSERT ON placement_offers
FOR EACH ROW
BEGIN
    UPDATE applications
    SET application_status = 'Offered'
    WHERE application_id = NEW.application_id;
END //
DELIMITER ;

-- Trigger 2: Prevent updating CGPA to out-of-bound values
DELIMITER //
CREATE TRIGGER trg_check_cgpa_update
BEFORE UPDATE ON students
FOR EACH ROW
BEGIN
    IF NEW.cgpa < 0.00 OR NEW.cgpa > 10.00 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Validation Error: CGPA must be between 0.00 and 10.00';
    END IF;
END //
DELIMITER ;
