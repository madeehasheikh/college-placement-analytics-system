import os
import random
import datetime
from decimal import Decimal
import mysql.connector
from dotenv import load_dotenv

# Load environment variables from .env if present
load_dotenv()

# Database connection credentials (defaulting to standard local settings)
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "placement_analytics_db")

def get_connection(include_db=True):
    try:
        if include_db:
            return mysql.connector.connect(
                host=DB_HOST,
                user=DB_USER,
                password=DB_PASSWORD,
                database=DB_NAME
            )
        else:
            return mysql.connector.connect(
                host=DB_HOST,
                user=DB_USER,
                password=DB_PASSWORD
            )
    except mysql.connector.Error as err:
        print(f"Connection Error: {err}")
        return None

def execute_schema(conn, schema_path):
    print("Executing database schema from schema.sql...")
    cursor = conn.cursor()
    
    with open(schema_path, 'r') as f:
        schema_content = f.read()

    # Remove SQL comments
    lines = []
    for line in schema_content.split('\n'):
        stripped = line.strip()
        if not stripped.startswith('--') and not stripped.startswith('#'):
            lines.append(line)
    clean_schema = '\n'.join(lines)

    # Split script by DELIMITER
    parts = clean_schema.split('DELIMITER')
    
    for part in parts:
        part = part.strip()
        if not part:
            continue
        
        # If it starts with '//', it's a procedural block (stored procedure or trigger)
        if part.startswith('//'):
            # Extract content between the first '//' and the next '//'
            subparts = part.split('//')
            if len(subparts) > 1:
                query = subparts[1].strip()
                if query:
                    try:
                        cursor.execute(query)
                    except mysql.connector.Error as e:
                        print(f"Error executing procedural query:\n{query}\nError: {e}")
        elif part.startswith(';'):
            # Standard queries that immediately follow a DELIMITER ; statement
            subqueries = part[1:].strip().split(';')
            for q in subqueries:
                q = q.strip()
                if q:
                    try:
                        cursor.execute(q)
                    except mysql.connector.Error as e:
                        print(f"Error executing standard query (after delimiter):\n{q}\nError: {e}")
        else:
            # Standard queries separated by ;
            queries = part.split(';')
            for q in queries:
                q = q.strip()
                if q:
                    try:
                        cursor.execute(q)
                    except mysql.connector.Error as e:
                        print(f"Error executing query:\n{q}\nError: {e}")
                        
    conn.commit()
    cursor.close()
    print("Schema executed successfully!")

def seed_database():
    conn = get_connection(include_db=True)
    if not conn:
        print("Database connection failed. Seeding aborted.")
        return

    cursor = conn.cursor()

    # 1. Seed Departments
    print("Seeding Departments...")
    depts = [
        ("Computer Science & Engineering", "CSE"),
        ("Information Science & Engineering", "ISE"),
        ("Electronics & Communication Engineering", "ECE"),
        ("Electrical & Electronics Engineering", "EEE"),
        ("Mechanical Engineering", "ME"),
        ("Civil Engineering", "CE"),
        ("Artificial Intelligence & Machine Learning", "AIML"),
        ("Data Science", "DS"),
        ("Biotechnology", "BT"),
        ("Chemical Engineering", "CH")
    ]
    cursor.executemany(
        "INSERT INTO departments (dept_name, dept_code) VALUES (%s, %s)",
        depts
    )
    conn.commit()
    
    # Retrieve dept_ids
    cursor.execute("SELECT dept_id, dept_code FROM departments")
    dept_map = {code: id for (id, code) in cursor.fetchall()}
    dept_ids = list(dept_map.values())

    # 2. Seed Skills
    print("Seeding Skills...")
    skills_data = [
        ("Python", "Technical"), ("Java", "Technical"), ("C++", "Technical"), 
        ("SQL", "Technical"), ("HTML/CSS", "Technical"), ("React", "Technical"), 
        ("Node.js", "Technical"), ("Cloud Computing (AWS/GCP)", "Technical"), 
        ("Docker & Kubernetes", "Technical"), ("Git/GitHub", "Technical"), 
        ("Machine Learning", "Technical"), ("PowerBI/Tableau", "Technical"), 
        ("Excel", "Technical"), 
        ("Communication Skills", "Soft Skill"), ("Leadership", "Soft Skill"), 
        ("Teamwork & Collaboration", "Soft Skill"), 
        ("Problem Solving", "Analytical"), ("Data Structures & Algorithms", "Analytical"), 
        ("Quantitative Aptitude", "Analytical"), ("Critical Thinking", "Analytical")
    ]
    cursor.executemany(
        "INSERT INTO skills (skill_name, category) VALUES (%s, %s)",
        skills_data
    )
    conn.commit()
    
    # Retrieve skill ids
    cursor.execute("SELECT skill_id FROM skills")
    skill_ids = [r[0] for r in cursor.fetchall()]

    # 3. Seed Students (350 Students)
    print("Seeding Students...")
    first_names = [
        "Rahul", "Rohan", "Sneha", "Priya", "Amit", "Vikram", "Neha", "Pooja", "Anjali", "Abhishek",
        "Karan", "Arjun", "Deepika", "Varun", "Karthik", "Divya", "Aishwarya", "Sai", "Harsh", "Yash",
        "Pranav", "Nikhil", "Riya", "Kavya", "Swati", "Gaurav", "Kunal", "Sandeep", "Manoj", "Suresh",
        "Aditya", "Alok", "Ananya", "Ishaan", "Kshitij", "Meera", "Prisha", "Rithvik", "Shreya", "Tanvi"
    ]
    last_names = [
        "Sharma", "Verma", "Gupta", "Iyer", "Patel", "Reddy", "Kumar", "Singh", "Joshi", "Mehta",
        "Rao", "Nair", "Roy", "Das", "Sen", "Bose", "Choudhury", "Deshmukh", "Kulkarni", "Patil",
        "Bhat", "Hegde", "Shenoy", "Kamath", "Pillai", "Mishra", "Pandey", "Trivedi", "Dubey", "Dwivedi",
        "Jha", "Chawla", "Malhotra", "Kapoor", "Bansal", "Goel", "Aggarwal", "Sarin", "Jain", "Saxena"
    ]
    genders = ['M', 'F']
    
    students_list = []
    emails_set = set()
    phones_set = set()

    for i in range(1, 351):
        fname = random.choice(first_names)
        lname = random.choice(last_names)
        gender = 'F' if fname in ["Sneha", "Priya", "Neha", "Pooja", "Anjali", "Deepika", "Divya", "Aishwarya", "Riya", "Kavya", "Swati", "Ananya", "Meera", "Prisha", "Shreya", "Tanvi"] else 'M'
        
        # Ensure unique email
        email = f"{fname.lower()}.{lname.lower()}{i}@college.edu"
        
        # Ensure unique phone
        phone = f"{random.randint(60000, 99999)}{random.randint(10000, 99999)}"
        while phone in phones_set:
            phone = f"{random.randint(60000, 99999)}{random.randint(10000, 99999)}"
        phones_set.add(phone)

        dob = datetime.date(2003, 1, 1) + datetime.timedelta(days=random.randint(0, 1000))
        
        # Biased department distribution (more CSE/ISE/AIML/ECE than CE/ME/BT)
        dept_id = random.choices(
            dept_ids, 
            weights=[25, 20, 15, 10, 8, 5, 10, 10, 5, 2], 
            k=1
        )[0]
        
        # Academic profiles
        cgpa = round(random.uniform(5.5, 9.8), 2)
        tenth = round(random.uniform(65.0, 98.0), 2)
        twelfth = round(random.uniform(60.0, 97.0), 2)
        
        # Active vs total backlogs logic
        active_backlogs = 0
        if random.random() < 0.15:  # 15% have active backlogs
            active_backlogs = random.choices([1, 2, 3], weights=[70, 20, 10])[0]
        
        total_backlogs = active_backlogs
        if random.random() < 0.20:  # some have cleared backlogs in past
            total_backlogs += random.randint(1, 3)

        grad_year = 2026
        status = 'Active'

        students_list.append((fname, lname, email, phone, gender, dob, dept_id, cgpa, tenth, twelfth, active_backlogs, total_backlogs, grad_year, status))

    cursor.executemany(
        """INSERT INTO students 
           (first_name, last_name, email, phone, gender, dob, dept_id, cgpa, tenth_percentage, twelfth_percentage, active_backlogs, total_backlogs, graduation_year, status) 
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
        students_list
    )
    conn.commit()
    
    # Retrieve student_ids and their details
    cursor.execute("SELECT student_id, cgpa, active_backlogs FROM students")
    student_records = cursor.fetchall()
    student_ids = [r[0] for r in student_records]

    # 4. Seed Student Skills (Many-to-Many)
    print("Seeding Student Skills...")
    student_skills_data = []
    for s_id in student_ids:
        assigned_skills = random.sample(skill_ids, random.randint(3, 7))
        for sk_id in assigned_skills:
            student_skills_data.append((s_id, sk_id))
            
    cursor.executemany(
        "INSERT INTO student_skills (student_id, skill_id) VALUES (%s, %s)",
        student_skills_data
    )
    conn.commit()

    # 5. Seed Certifications
    print("Seeding Student Certifications...")
    certs_list = [
        ("AWS Certified Cloud Practitioner", "Amazon Web Services"),
        ("Oracle Certified Associate, Java Programmer", "Oracle"),
        ("Google Cloud Digital Leader", "Google"),
        ("Microsoft Azure Fundamentals", "Microsoft"),
        ("TensorFlow Developer Certificate", "Google / DeepLearning.AI"),
        ("Python for Data Science", "Coursera / IBM"),
        ("The Complete SQL Bootcamp", "Udemy"),
        ("Meta Front-End Developer", "Coursera / Meta"),
        ("Certified ScrumMaster", "Scrum Alliance")
    ]
    certs_data = []
    for s_id in random.sample(student_ids, 200): # 200 students get certifications
        cert_name, authority = random.choice(certs_list)
        issue_date = datetime.date(2024, 1, 1) + datetime.timedelta(days=random.randint(0, 500))
        expiry_date = issue_date + datetime.timedelta(days=730) if random.random() < 0.8 else None
        cred_id = f"CRED-{random.randint(100000, 999999)}"
        certs_data.append((s_id, cert_name, authority, issue_date, expiry_date, cred_id))

    cursor.executemany(
        "INSERT INTO certifications (student_id, cert_name, issuing_authority, issue_date, expiry_date, credential_id) VALUES (%s, %s, %s, %s, %s, %s)",
        certs_data
    )
    conn.commit()

    # 6. Seed Companies (50 Companies)
    print("Seeding Companies...")
    companies_data = [
        ("Google", "Technology", "https://google.com", "careers@google.com", "9876543210", "Mountain View, CA"),
        ("Microsoft", "Technology", "https://microsoft.com", "jobs@microsoft.com", "9876543211", "Redmond, WA"),
        ("Amazon", "Technology", "https://amazon.com", "hiring@amazon.com", "9876543212", "Seattle, WA"),
        ("Meta", "Technology", "https://meta.com", "careers@meta.com", "9876543213", "Menlo Park, CA"),
        ("Adobe", "Software", "https://adobe.com", "talent@adobe.com", "9876543214", "San Jose, CA"),
        ("Salesforce", "Software", "https://salesforce.com", "hiring@salesforce.com", "9876543215", "San Francisco, CA"),
        ("Cisco Systems", "Networking", "https://cisco.com", "careers@cisco.com", "9876543216", "San Jose, CA"),
        ("Intel Corporation", "Semiconductors", "https://intel.com", "jobs@intel.com", "9876543217", "Santa Clara, CA"),
        ("Qualcomm", "Semiconductors", "https://qualcomm.com", "careers@qualcomm.com", "9876543218", "San Diego, CA"),
        ("Oracle", "Technology", "https://oracle.com", "jobs@oracle.com", "9876543219", "Austin, TX"),
        ("IBM", "Technology", "https://ibm.com", "careers@ibm.com", "9876543220", "Armonk, NY"),
        ("HP Inc.", "Hardware", "https://hp.com", "hiring@hp.com", "9876543221", "Palo Alto, CA"),
        ("Dell Technologies", "Hardware", "https://dell.com", "jobs@dell.com", "9876543222", "Round Rock, TX"),
        ("SAP", "Software", "https://sap.com", "careers@sap.com", "9876543223", "Walldorf, Germany"),
        ("Tata Consultancy Services (TCS)", "IT Services", "https://tcs.com", "campus.hiring@tcs.com", "9876543224", "Mumbai, India"),
        ("Infosys", "IT Services", "https://infosys.com", "careers@infosys.com", "9876543225", "Bengaluru, India"),
        ("Accenture", "Consulting", "https://accenture.com", "campus@accenture.com", "9876543226", "Dublin, Ireland"),
        ("Capgemini", "IT Services", "https://capgemini.com", "hiring@capgemini.com", "9876543227", "Paris, France"),
        ("Cognizant", "IT Services", "https://cognizant.com", "campus@cognizant.com", "9876543228", "Teaneck, NJ"),
        ("Wipro", "IT Services", "https://wipro.com", "careers@wipro.com", "9876543229", "Bengaluru, India"),
        ("HCLTech", "IT Services", "https://hcltech.com", "jobs@hcltech.com", "9876543230", "Noida, India"),
        ("Deloitte", "Consulting", "https://deloitte.com", "careers@deloitte.com", "9876543231", "London, UK"),
        ("PwC", "Consulting", "https://pwc.com", "careers@pwc.com", "9876543232", "London, UK"),
        ("Ernst & Young (EY)", "Consulting", "https://ey.com", "jobs@ey.com", "9876543233", "London, UK"),
        ("KPMG", "Consulting", "https://kpmg.com", "careers@kpmg.com", "9876543234", "Amstelveen, Netherlands"),
        ("Uber", "Logistics/Tech", "https://uber.com", "careers@uber.com", "9876543235", "San Francisco, CA"),
        ("Stripe", "Fintech", "https://stripe.com", "hiring@stripe.com", "9876543236", "San Francisco, CA"),
        ("PayPal", "Fintech", "https://paypal.com", "careers@paypal.com", "9876543237", "San Jose, CA"),
        ("Flipkart", "E-commerce", "https://flipkart.com", "campus@flipkart.com", "9876543238", "Bengaluru, India"),
        ("Tech Mahindra", "IT Services", "https://techmahindra.com", "careers@techmahindra.com", "9876543239", "Pune, India"),
        ("Larsen & Toubro", "Engineering", "https://larsentoubro.com", "hiring@larsentoubro.com", "9876543240", "Mumbai, India"),
        ("Reliance Industries", "Conglomerate", "https://ril.com", "careers@ril.com", "9876543241", "Mumbai, India"),
        ("Tata Motors", "Automotive", "https://tatamotors.com", "careers@tatamotors.com", "9876543242", "Mumbai, India"),
        ("Mahindra & Mahindra", "Automotive", "https://mahindra.com", "careers@mahindra.com", "9876543243", "Mumbai, India"),
        ("Bajaj Auto", "Automotive", "https://bajajauto.com", "hiring@bajajauto.com", "9876543244", "Pune, India"),
        ("ITC Limited", "Conglomerate", "https://itcportal.com", "careers@itc.in", "9876543245", "Kolkata, India"),
        ("ICICI Bank", "Banking", "https://icicibank.com", "careers@icici.com", "9876543246", "Mumbai, India"),
        ("HDFC Bank", "Banking", "https://hdfcbank.com", "careers@hdfc.com", "9876543247", "Mumbai, India"),
        ("State Bank of India", "Banking", "https://sbi.co.in", "careers@sbi.co.in", "9876543248", "Mumbai, India"),
        ("PhonePe", "Fintech", "https://phonepe.com", "careers@phonepe.com", "9876543249", "Bengaluru, India"),
        ("Paytm", "Fintech", "https://paytm.com", "careers@paytm.com", "9876543250", "Noida, India"),
        ("Cred", "Fintech", "https://cred.club", "hiring@cred.club", "9876543251", "Bengaluru, India"),
        ("Zomato", "Foodtech", "https://zomato.com", "careers@zomato.com", "9876543252", "Gurugram, India"),
        ("Swiggy", "Foodtech", "https://swiggy.im", "careers@swiggy.in", "9876543253", "Bengaluru, India"),
        ("Ola Cabs", "Logistics/Tech", "https://olacabs.com", "careers@olacabs.com", "9876543254", "Bengaluru, India"),
        ("Nykaa", "E-commerce", "https://nykaa.com", "careers@nykaa.com", "9876543255", "Mumbai, India"),
        ("Zoho Corporation", "Software", "https://zoho.com", "careers@zohocorp.com", "9876543256", "Chennai, India"),
        ("Freshworks", "Software", "https://freshworks.com", "careers@freshworks.com", "9876543257", "Chennai, India"),
        ("Goldman Sachs", "Finance", "https://goldmansachs.com", "careers@gs.com", "9876543258", "New York, NY"),
        ("Morgan Stanley", "Finance", "https://morganstanley.com", "careers@ms.com", "9876543259", "New York, NY")
    ]
    cursor.executemany(
        "INSERT INTO companies (company_name, industry, website, contact_email, contact_phone, headquarters) VALUES (%s, %s, %s, %s, %s, %s)",
        companies_data
    )
    conn.commit()
    
    # Retrieve company IDs
    cursor.execute("SELECT company_id, company_name FROM companies")
    company_map = {name: id for (id, name) in cursor.fetchall()}
    company_ids = list(company_map.values())

    # 7. Seed Job Roles (150 Job Roles)
    print("Seeding Job Roles...")
    job_titles = [
        "Software Engineer", "Associate Software Engineer", "System Engineer", "Data Analyst", 
        "Cloud Consultant", "Quality Assurance Engineer", "Business Analyst", "Full Stack Developer", 
        "DevOps Engineer", "Embedded Systems Engineer", "UI/UX Designer", "Software Development Engineer (SDE)"
    ]
    
    jobs_data = []
    # Ensure every company has at least 2 roles, some have more
    for company_name, c_id in company_map.items():
        # Packages offered depend on tier
        if company_name in ["Google", "Microsoft", "Amazon", "Meta", "Goldman Sachs", "Morgan Stanley"]:
            # Tier 1 Tech / Finance
            packages = [18.00, 22.00, 28.00, 35.00, 42.00, 45.00]
            cgpa_criteria = [7.50, 8.00, 8.50]
            backlog_criteria = [0]
        elif company_name in ["Adobe", "Salesforce", "Cisco Systems", "Qualcomm", "Oracle", "Uber", "Stripe", "PayPal", "Cred", "Zoho Corporation"]:
            # Tier 2 Product / Tech
            packages = [10.00, 12.50, 14.00, 16.00, 18.00, 20.00]
            cgpa_criteria = [7.00, 7.50, 8.00]
            backlog_criteria = [0, 1]
        elif company_name in ["TCS", "Infosys", "Accenture", "Capgemini", "Cognizant", "Wipro", "HCLTech", "Tech Mahindra"]:
            # Tier 3 Services
            packages = [3.60, 4.50, 6.50, 7.50, 8.00]
            cgpa_criteria = [6.00, 6.50, 7.00]
            backlog_criteria = [0, 1, 2]
        else:
            # General conglomerates / banking / retail tech
            packages = [5.00, 6.50, 8.00, 10.00, 12.00, 15.00]
            cgpa_criteria = [6.50, 7.00, 7.50]
            backlog_criteria = [0, 1]

        num_roles = random.randint(2, 4)
        for _ in range(num_roles):
            title = random.choice(job_titles)
            jtype = random.choices(["Full-time", "Internship", "Contract"], weights=[80, 15, 5])[0]
            pkg = Decimal(str(random.choice(packages)))
            min_cgpa = Decimal(str(random.choice(cgpa_criteria)))
            max_backlogs = random.choice(backlog_criteria)
            status = 'Open' if random.random() < 0.85 else 'Closed'
            desc = f"Exciting opportunity for a {title} at {company_name} to work on cutting edge products."
            
            jobs_data.append((c_id, title, desc, jtype, pkg, min_cgpa, max_backlogs, status))
            
    cursor.executemany(
        "INSERT INTO job_roles (company_id, job_title, job_description, job_type, package_lpa, eligibility_min_cgpa, eligibility_max_backlogs, job_status) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
        jobs_data
    )
    conn.commit()

    # Retrieve job ids and their criteria
    cursor.execute("SELECT job_id, package_lpa, eligibility_min_cgpa, eligibility_max_backlogs, job_status FROM job_roles")
    job_records = cursor.fetchall()
    # Format: (job_id, package, min_cgpa, max_backlogs, status)

    # 8. Seed Applications (900+ Applications)
    print("Seeding Applications...")
    applications_data = []
    # To prevent duplicate applications (student_id, job_id must be unique)
    applied_pairs = set()
    
    # Let's generate a list of applications matching eligibility criteria
    attempts = 0
    # Keep adding until we have around 950 applications
    while len(applications_data) < 950 and attempts < 10000:
        attempts += 1
        student = random.choice(student_records)
        s_id, s_cgpa, s_backlogs = student
        
        job = random.choice(job_records)
        j_id, j_pkg, j_min_cgpa, j_max_backlogs, j_status = job
        
        # Check eligibility and ensure unique pair
        if (s_cgpa >= j_min_cgpa) and (s_backlogs <= j_max_backlogs) and ((s_id, j_id) not in applied_pairs):
            applied_pairs.add((s_id, j_id))
            
            # Application date between Jan 2026 and May 2026
            app_date = datetime.date(2026, 1, 1) + datetime.timedelta(days=random.randint(0, 120))
            
            # Initial status is Applied, it will be updated based on interviews
            app_status = 'Applied'
            applications_data.append((s_id, j_id, app_date, app_status))
            
    cursor.executemany(
        "INSERT INTO applications (student_id, job_id, application_date, application_status) VALUES (%s, %s, %s, %s)",
        applications_data
    )
    conn.commit()

    # Retrieve all inserted applications
    cursor.execute("SELECT application_id, student_id, job_id, application_date FROM applications")
    app_records = cursor.fetchall()
    # Format: (application_id, student_id, job_id, application_date)

    # 9. Seed Interview Rounds & Placement Offers (Hiring Funnel)
    # We want roughly:
    # - 35% of apps fail immediate shortlisting (status -> 'Rejected')
    # - 65% proceed to Round 1 (Aptitude)
    #   - 60% of these pass Round 1 (Cleared) -> Proceed to Round 2 (Technical)
    #   - 40% fail Round 1 (Failed) -> App status becomes 'Rejected'
    # - Out of those in Round 2:
    #   - 55% pass Round 2 (Cleared) -> Proceed to Round 3 (HR)
    #   - 45% fail Round 2 (Failed) -> App status becomes 'Rejected'
    # - Out of those in Round 3:
    #   - 80% pass Round 3 (Cleared) -> Receive Placement Offer
    #   - 20% fail Round 3 (Failed) -> App status becomes 'Rejected'
    
    print("Processing Interview Funnel and generating Placement Offers...")
    interview_rounds_data = []
    placement_offers_data = []
    
    app_updates = [] # to store (status, application_id)
    
    for app in app_records:
        app_id, s_id, j_id, app_date = app
        
        roll = random.random()
        if roll < 0.35:
            # Immediate rejection
            app_updates.append(('Rejected', app_id))
        else:
            # Shortlisted for Round 1: Aptitude
            r1_date = app_date + datetime.timedelta(days=random.randint(3, 7))
            r1_roll = random.random()
            
            if r1_roll < 0.40:
                # Failed Round 1
                interview_rounds_data.append((app_id, 1, 'Aptitude', r1_date, 'Failed', 'Poor performance in quantitative aptitude.'))
                app_updates.append(('Rejected', app_id))
            else:
                # Cleared Round 1
                interview_rounds_data.append((app_id, 1, 'Aptitude', r1_date, 'Cleared', 'Strong logical reasoning and aptitude skills.'))
                app_updates.append(('Shortlisted', app_id))
                
                # Proceed to Round 2: Technical
                r2_date = r1_date + datetime.timedelta(days=random.randint(4, 10))
                r2_roll = random.random()
                
                if r2_roll < 0.45:
                    # Failed Round 2
                    interview_rounds_data.append((app_id, 2, 'Technical', r2_date, 'Failed', 'Lacked clear coding/database fundamentals.'))
                    app_updates.append(('Rejected', app_id))
                else:
                    # Cleared Round 2
                    interview_rounds_data.append((app_id, 2, 'Technical', r2_date, 'Cleared', 'Excellent coding skills, clear SQL knowledge.'))
                    
                    # Proceed to Round 3: HR
                    r3_date = r2_date + datetime.timedelta(days=random.randint(3, 7))
                    r3_roll = random.random()
                    
                    if r3_roll < 0.20:
                        # Failed Round 3
                        interview_rounds_data.append((app_id, 3, 'HR', r3_date, 'Failed', 'Communication gaps or cultural mismatch.'))
                        app_updates.append(('Rejected', app_id))
                    else:
                        # Cleared Round 3
                        interview_rounds_data.append((app_id, 3, 'HR', r3_date, 'Cleared', 'Confident, good communication, ready to join.'))
                        
                        # Generate placement offer!
                        # Get package_lpa for this job to base the offer package
                        cursor.execute("SELECT package_lpa FROM job_roles WHERE job_id = %s", (j_id,))
                        job_pkg = cursor.fetchone()[0]
                        # Offer package is job package plus or minus minor performance modifier
                        perf_modifier = Decimal(str(random.choice([-0.50, 0.00, 0.50, 1.00, 2.00])))
                        offer_pkg = max(Decimal('3.00'), job_pkg + perf_modifier)
                        
                        offer_date = r3_date + datetime.timedelta(days=random.randint(2, 5))
                        joining_date = datetime.date(2026, 7, 1)
                        acceptance = random.choices(['Pending', 'Accepted', 'Rejected'], weights=[15, 70, 15])[0]
                        letter_url = f"http://portal.college.edu/offers/letter_{app_id}.pdf"
                        
                        placement_offers_data.append((app_id, offer_pkg, joining_date, acceptance, offer_date, letter_url))

    print(f"Bulk-inserting {len(interview_rounds_data)} Interview Rounds...")
    cursor.executemany(
        "INSERT INTO interview_rounds (application_id, round_number, round_name, round_date, round_status, feedback) VALUES (%s, %s, %s, %s, %s, %s)",
        interview_rounds_data
    )
    conn.commit()

    print(f"Bulk-inserting {len(placement_offers_data)} Placement Offers...")
    cursor.executemany(
        "INSERT INTO placement_offers (application_id, package_offered, joining_date, acceptance_status, offer_date, offer_letter_url) VALUES (%s, %s, %s, %s, %s, %s)",
        placement_offers_data
    )
    conn.commit()

    print("Updating Application Statuses based on hiring process results...")
    # Update applications with their final statuses
    # (Note: placement_offers trigger will automatically update applications that received offers to 'Offered')
    # Let's perform manual updates for rejections, shortlists, etc.
    cursor.executemany(
        "UPDATE applications SET application_status = %s WHERE application_id = %s",
        app_updates
    )
    conn.commit()

    # 10. Process acceptance workflow using Stored Procedure `sp_record_placement_acceptance`
    # This will demonstrate real transactional logic
    print("Executing Stored Procedure sp_record_placement_acceptance for 'Accepted' offers...")
    cursor.execute("SELECT offer_id FROM placement_offers WHERE acceptance_status = 'Accepted'")
    accepted_offer_ids = [r[0] for r in cursor.fetchall()]

    success_count = 0
    for offer_id in accepted_offer_ids:
        # Call procedural transaction
        try:
            cursor.callproc('sp_record_placement_acceptance', (offer_id, ""))
            # Stored procedure outputs are fetched slightly differently in connector
            # But the transaction runs inside MySQL, so updates will take effect
            success_count += 1
        except mysql.connector.Error as e:
            print(f"Error executing procedure for Offer {offer_id}: {e}")

    conn.commit()
    print(f"Successfully processed {success_count} offers through transactional Stored Procedure!")

    # Final summary counts
    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM companies")
    total_companies = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM job_roles")
    total_jobs = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM applications")
    total_apps = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM interview_rounds")
    total_rounds = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM placement_offers")
    total_offers = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM students WHERE status = 'Placed'")
    total_placed = cursor.fetchone()[0]

    print("\n" + "="*40)
    print("DATABASE SEEDING COMPLETED SUCCESSFULLY")
    print("="*40)
    print(f"Total Departments: 10")
    print(f"Total Students:    {total_students} (Required: 300+)")
    print(f"Total Companies:   {total_companies} (Required: 50+)")
    print(f"Total Job Roles:   {total_jobs} (Required: 150+)")
    print(f"Total Applications:{total_apps} (Required: 800+)")
    print(f"Total Interviews:  {total_rounds} (Required: 500+)")
    print(f"Total Offers:      {total_offers} (Required: 250+)")
    print(f"Total Placed:      {total_placed} (Placement Rate: {round(total_placed/total_students*100, 2)}%)")
    print("="*40 + "\n")

    cursor.close()
    conn.close()

if __name__ == "__main__":
    # Setup database first (Create database if not exists, and run schema)
    print("Connecting to MySQL to setup database...")
    setup_conn = get_connection(include_db=False)
    if setup_conn:
        setup_cursor = setup_conn.cursor()
        setup_cursor.execute("CREATE DATABASE IF NOT EXISTS placement_analytics_db")
        setup_conn.commit()
        setup_cursor.close()
        setup_conn.close()

        # Connect to newly created database to execute schema and seed
        conn = get_connection(include_db=True)
        if conn:
            # Identify path of schema.sql relative to seed_data.py
            current_dir = os.path.dirname(os.path.abspath(__file__))
            schema_sql_path = os.path.join(current_dir, "schema.sql")
            
            execute_schema(conn, schema_sql_path)
            conn.close()
            
            # Run Seeding
            seed_database()
        else:
            print("Could not connect to database after creation.")
    else:
        print("Could not connect to MySQL server. Ensure MySQL is running.")
