import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
import db_helper
from datetime import datetime
import io

# Set Page Config
st.set_page_config(
    page_title="College Placement Analytics & Management System",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Set matplotlib style for high-quality charts
matplotlib.rcParams['figure.facecolor'] = '#ffffff'
matplotlib.rcParams['axes.facecolor'] = '#f8f9fa'
matplotlib.rcParams['axes.edgecolor'] = '#dee2e6'
matplotlib.rcParams['axes.grid'] = True
matplotlib.rcParams['grid.color'] = '#e9ecef'
matplotlib.rcParams['font.size'] = 9

# Apply Custom CSS for Premium UI Aesthetics (Inter Font, Sleek Cards, Shadows, and Gradients)
st.markdown("""
<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&display=swap" rel="stylesheet">
<style>
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }
    .main-title {
        font-size: 2.5rem;
        font-weight: 800;
        background: linear-gradient(90deg, #4F46E5, #06B6D4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
    }
    .subtitle {
        font-size: 1.1rem;
        color: #6B7280;
        margin-bottom: 2rem;
    }
    .kpi-card {
        background-color: #FFFFFF;
        border: 1px solid #E5E7EB;
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03);
        transition: transform 0.2s, box-shadow 0.2s;
        text-align: center;
    }
    .kpi-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.05), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
        border-color: #3B82F6;
    }
    .kpi-value {
        font-size: 2rem;
        font-weight: 700;
        color: #1E3A8A;
        margin: 0.3rem 0;
    }
    .kpi-label {
        font-size: 0.85rem;
        color: #4B5563;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        font-weight: 600;
    }
    .kpi-trend {
        font-size: 0.8rem;
        color: #10B981;
        font-weight: 500;
    }
</style>
""", unsafe_allow_html=True)

# Helper function to render a custom KPI Card
def render_kpi(label, value, trend_text=None, col=None):
    card_html = f"""
    <div class="kpi-card">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-trend">{trend_text if trend_text else ""}</div>
    </div>
    """
    if col:
        col.markdown(card_html, unsafe_allow_html=True)
    else:
        st.markdown(card_html, unsafe_allow_html=True)

# Sidebar - Database Connection Settings & Management
st.sidebar.markdown("### ⚙️ Database Configuration")
db_host = st.sidebar.text_input("MySQL Host", value="localhost")
db_user = st.sidebar.text_input("Username", value="root")
db_password = st.sidebar.text_input("Password", type="password", value="")
db_name = st.sidebar.text_input("Database Name", value="placement_analytics_db")
db_port = st.sidebar.number_input("Port", value=3306)

# Test/Reconnect button in Sidebar
if st.sidebar.button("🔌 Reconnect Database"):
    overrides = {
        "host": db_host,
        "user": db_user,
        "password": db_password,
        "database": db_name,
        "port": db_port
    }
    success, msg = db_helper.init_connection_pool(overrides)
    if success:
        st.sidebar.success("Connected to database successfully!")
    else:
        st.sidebar.error(f"Failed: {msg}")

# Initialize database pool if not initialized
if db_helper._connection_pool is None:
    db_helper.init_connection_pool({
        "host": db_host,
        "user": db_user,
        "password": db_password,
        "database": db_name,
        "port": db_port
    })

# Verify connection status
connection_active = False
try:
    test_conn = db_helper.get_db_connection()
    test_conn.close()
    connection_active = True
except Exception as e:
    st.error(f"⚠️ Unable to connect to the database. Make sure MySQL is running and database is seeded. Error: {e}")

if connection_active:
    # Header Section
    st.markdown("<div class='main-title'>College Placement Analytics & Management System</div>", unsafe_allow_html=True)
    st.markdown("<div class='subtitle'>Real-time dashboard for recruitment funnels, academic eligibility modeling, and corporate hiring trends.</div>", unsafe_allow_html=True)

    # Layout Tabs
    tab_overview, tab_depts, tab_recruiting, tab_students, tab_admin = st.tabs([
        "📊 Executive Overview",
        "🏫 Department & Skills",
        "🏢 Recruiter & Job Insights",
        "🔍 Student Directory & Search",
        "⚡ Eligibility Matcher & Admin"
    ])

    # ==========================================
    # TAB 1: EXECUTIVE OVERVIEW
    # ==========================================
    with tab_overview:
        # Load core metrics
        with st.spinner("Analyzing campus placement metrics..."):
            # Queries for metrics
            df_total_studs = db_helper.run_query("SELECT COUNT(*) as cnt FROM students")
            df_placed_studs = db_helper.run_query("SELECT COUNT(*) as cnt FROM students WHERE status='Placed'")
            df_opt_out = db_helper.run_query("SELECT COUNT(*) as cnt FROM students WHERE status='Opted Out'")
            df_companies = db_helper.run_query("SELECT COUNT(DISTINCT company_id) as cnt FROM companies")
            df_jobs = db_helper.run_query("SELECT COUNT(*) as cnt FROM job_roles WHERE job_status='Open'")
            df_packages = db_helper.run_query("SELECT MAX(package_offered) as max_pkg, MIN(package_offered) as min_pkg, AVG(package_offered) as avg_pkg FROM placement_offers WHERE acceptance_status='Accepted'")

        tot_stud = int(df_total_studs["cnt"].iloc[0]) if not df_total_studs.empty else 0
        placed_stud = int(df_placed_studs["cnt"].iloc[0]) if not df_placed_studs.empty else 0
        opt_out = int(df_opt_out["cnt"].iloc[0]) if not df_opt_out.empty else 0
        tot_comp = int(df_companies["cnt"].iloc[0]) if not df_companies.empty else 0
        open_jobs = int(df_jobs["cnt"].iloc[0]) if not df_jobs.empty else 0
        
        eligible_stud = tot_stud - opt_out
        placement_pct = round((placed_stud / eligible_stud * 100), 2) if eligible_stud > 0 else 0.00
        
        max_p = float(df_packages["max_pkg"].iloc[0]) if not df_packages.empty and df_packages["max_pkg"].iloc[0] is not None else 0.0
        min_p = float(df_packages["min_pkg"].iloc[0]) if not df_packages.empty and df_packages["min_pkg"].iloc[0] is not None else 0.0
        avg_p = float(df_packages["avg_pkg"].iloc[0]) if not df_packages.empty and df_packages["avg_pkg"].iloc[0] is not None else 0.0

        # Render KPI cards
        kpi_cols = st.columns(6)
        render_kpi("Registered Students", f"{tot_stud}", f"Eligible: {eligible_stud}", kpi_cols[0])
        render_kpi("Placed Students", f"{placed_stud}", f"Opted Out: {opt_out}", kpi_cols[1])
        render_kpi("Placement Rate", f"{placement_pct}%", "Target: 80%+", kpi_cols[2])
        render_kpi("Highest Package", f"{max_p:.1f} LPA", "Elite Offer", kpi_cols[3])
        render_kpi("Average Package", f"{avg_p:.2f} LPA", "Mean CTC", kpi_cols[4])
        render_kpi("Active Recruiters", f"{tot_comp}", f"{open_jobs} Open Roles", kpi_cols[5])

        st.write("---")

        # Overview Visualizations
        col1, col2 = st.columns([3, 2])

        with col1:
            st.markdown("#### 📅 Monthly Placement Trend")
            df_trend = db_helper.run_query("""
                SELECT 
                    DATE_FORMAT(offer_date, '%b %Y') AS month_name,
                    MIN(offer_date) as min_date,
                    COUNT(offer_id) AS offers_released
                FROM placement_offers
                GROUP BY month_name
                ORDER BY min_date ASC
            """)
            
            if not df_trend.empty:
                fig, ax = plt.subplots(figsize=(10, 4.5))
                # Plot line with marker
                ax.plot(df_trend['month_name'], df_trend['offers_released'], marker='o', linewidth=3, color='#4F46E5', label='Offers Released')
                ax.fill_between(df_trend['month_name'], df_trend['offers_released'], color='#818CF8', alpha=0.2)
                
                # Visual enhancements
                ax.spines['top'].set_visible(False)
                ax.spines['right'].set_visible(False)
                ax.set_ylabel('Number of Offers', fontweight='bold', color='#4B5563')
                ax.tick_params(colors='#4B5563')
                plt.title('Monthly Offers Extended Trends (2026)', fontsize=11, fontweight='bold', color='#1E3A8A', pad=15)
                
                for i, txt in enumerate(df_trend['offers_released']):
                    ax.annotate(txt, (df_trend['month_name'].iloc[i], df_trend['offers_released'].iloc[i] + 3), ha='center', fontweight='bold', color='#312E81')
                
                st.pyplot(fig)
            else:
                st.info("No monthly trend data available.")

        with col2:
            st.markdown("#### 💰 Salary Package Distribution")
            df_offers = db_helper.run_query("SELECT package_offered FROM placement_offers WHERE acceptance_status='Accepted'")
            if not df_offers.empty:
                fig, ax = plt.subplots(figsize=(7, 5))
                ax.hist(df_offers['package_offered'], bins=12, edgecolor='#dee2e6', color='#06B6D4', alpha=0.85)
                
                ax.spines['top'].set_visible(False)
                ax.spines['right'].set_visible(False)
                ax.set_xlabel('Package in LPA (Lakhs Per Annum)', fontweight='bold', color='#4B5563')
                ax.set_ylabel('Frequency (Students)', fontweight='bold', color='#4B5563')
                plt.title('Distribution of Placed Packages', fontsize=11, fontweight='bold', color='#1E3A8A', pad=15)
                
                st.pyplot(fig)
            else:
                st.info("No salary package data available.")

    # ==========================================
    # TAB 2: DEPARTMENT & SKILLS
    # ==========================================
    with tab_depts:
        st.markdown("### 🏫 Departmental & Skill Demands Analysis")
        col_d1, col_d2 = st.columns(2)

        with col_d1:
            st.markdown("#### 📈 Department-wise Placement Rates")
            # Get placement rate by department
            df_dept_stats = db_helper.run_query("""
                SELECT 
                    d.dept_code,
                    COUNT(s.student_id) AS total_students,
                    SUM(CASE WHEN s.status = 'Placed' THEN 1 ELSE 0 END) AS placed_students,
                    ROUND(SUM(CASE WHEN s.status = 'Placed' THEN 1 ELSE 0 END) / SUM(CASE WHEN s.status <> 'Opted Out' THEN 1 ELSE 0 END) * 100, 2) AS placement_pct,
                    ROUND(AVG(CASE WHEN s.status = 'Placed' THEN o.package_offered ELSE NULL END), 2) AS avg_pkg
                FROM departments d
                INNER JOIN students s ON d.dept_id = s.dept_id
                LEFT JOIN applications a ON s.student_id = a.student_id AND a.application_status = 'Offered'
                LEFT JOIN placement_offers o ON a.application_id = o.application_id AND o.acceptance_status = 'Accepted'
                GROUP BY d.dept_id, d.dept_code
                ORDER BY placement_pct DESC
            """)

            if not df_dept_stats.empty:
                fig, ax = plt.subplots(figsize=(8, 5))
                # Soft palette colors
                colors = ['#4F46E5', '#6366F1', '#818CF8', '#A5B4FC', '#C7D2FE', '#312E81', '#4338CA', '#3730A3']
                bars = ax.bar(df_dept_stats['dept_code'], df_dept_stats['placement_pct'], color=colors[:len(df_dept_stats)], width=0.6)
                
                ax.spines['top'].set_visible(False)
                ax.spines['right'].set_visible(False)
                ax.set_ylabel('Placement Percentage (%)', fontweight='bold', color='#4B5563')
                ax.set_ylim(0, 110)
                plt.title('Campus Placement Rate by Academic Branch', fontsize=11, fontweight='bold', color='#1E3A8A', pad=15)
                
                # Annotate bars
                for bar in bars:
                    yval = bar.get_height()
                    ax.text(bar.get_x() + bar.get_width()/2, yval + 1, f"{yval:.1f}%", ha='center', va='bottom', fontweight='bold')
                
                st.pyplot(fig)
            else:
                st.info("No department stats available.")

        with col_d2:
            st.markdown("#### 🛠️ Skill-wise Student Selection Count")
            df_skill_stats = db_helper.run_query("""
                SELECT 
                    sk.skill_name,
                    COUNT(DISTINCT s.student_id) AS placed_students_count
                FROM skills sk
                INNER JOIN student_skills ss ON sk.skill_id = ss.skill_id
                INNER JOIN students s ON ss.student_id = s.student_id
                WHERE s.status = 'Placed'
                GROUP BY sk.skill_id, sk.skill_name
                ORDER BY placed_students_count DESC
                LIMIT 10
            """)

            if not df_skill_stats.empty:
                fig, ax = plt.subplots(figsize=(8, 5))
                # Horizontal bar chart
                bars = ax.barh(df_skill_stats['skill_name'][::-1], df_skill_stats['placed_students_count'][::-1], color='#06B6D4', height=0.6)
                
                ax.spines['top'].set_visible(False)
                ax.spines['right'].set_visible(False)
                ax.set_xlabel('Number of Placed Students possessing the Skill', fontweight='bold', color='#4B5563')
                plt.title('Top 10 High-Demand Skills for Placed Students', fontsize=11, fontweight='bold', color='#1E3A8A', pad=15)
                
                for bar in bars:
                    width = bar.get_width()
                    ax.text(width + 1, bar.get_y() + bar.get_height()/2, f"{int(width)}", ha='left', va='center', fontweight='bold')

                st.pyplot(fig)
            else:
                st.info("No skill analytics data available.")

        # Show Table detail
        st.markdown("#### 📂 Department Placement Performance Ledger")
        st.dataframe(df_dept_stats, use_container_width=True)
        
        # Download report
        csv_buffer = io.StringIO()
        df_dept_stats.to_csv(csv_buffer, index=False)
        st.download_button(
            label="📥 Export Department Report to CSV",
            data=csv_buffer.getvalue(),
            file_name="department_placement_performance.csv",
            mime="text/csv"
        )

    # ==========================================
    # TAB 3: RECRUITER & JOB INSIGHTS
    # ==========================================
    with tab_recruiting:
        st.markdown("### 🏢 Recruiter Metrics and Job Distribution")
        col_r1, col_r2 = st.columns(2)

        with col_r1:
            st.markdown("#### 🏆 Top recruiting Companies (by Offers Accepted)")
            df_top_recruiters = db_helper.run_query("""
                SELECT 
                    company_name,
                    offers_accepted,
                    max_package_lpa,
                    avg_package_lpa
                FROM v_company_hiring_stats
                ORDER BY offers_accepted DESC
                LIMIT 8
            """)

            if not df_top_recruiters.empty:
                fig, ax = plt.subplots(figsize=(8, 5))
                bars = ax.bar(df_top_recruiters['company_name'], df_top_recruiters['offers_accepted'], color='#3B82F6', width=0.5)
                ax.spines['top'].set_visible(False)
                ax.spines['right'].set_visible(False)
                ax.set_ylabel('Total Offers Accepted', fontweight='bold', color='#4B5563')
                plt.title('Top Recruiter Placement Volumes', fontsize=11, fontweight='bold', color='#1E3A8A', pad=15)
                plt.xticks(rotation=45, ha='right')
                
                for bar in bars:
                    yval = bar.get_height()
                    ax.text(bar.get_x() + bar.get_width()/2, yval + 0.5, f"{int(yval)}", ha='center', va='bottom', fontweight='bold')
                
                st.pyplot(fig)
            else:
                st.info("No top recruiter data available.")

        with col_r2:
            st.markdown("#### 🏷️ Hiring Distribution by Industry")
            df_ind_distribution = db_helper.run_query("""
                SELECT 
                    c.industry,
                    COUNT(o.offer_id) AS placements
                FROM companies c
                INNER JOIN job_roles j ON c.company_id = j.company_id
                INNER JOIN applications a ON j.job_id = a.job_id
                INNER JOIN placement_offers o ON a.application_id = o.application_id
                WHERE o.acceptance_status = 'Accepted'
                GROUP BY c.industry
                ORDER BY placements DESC
            """)

            if not df_ind_distribution.empty:
                fig, ax = plt.subplots(figsize=(7, 5))
                # Pie Chart
                colors = ['#4F46E5', '#06B6D4', '#F59E0B', '#10B981', '#EC4899', '#8B5CF6']
                ax.pie(
                    df_ind_distribution['placements'], 
                    labels=df_ind_distribution['industry'], 
                    autopct='%1.1f%%',
                    startangle=140, 
                    colors=colors[:len(df_ind_distribution)],
                    textprops={'fontsize': 8, 'fontweight': 'semibold'},
                    wedgeprops={'edgecolor': 'w', 'linewidth': 1.5}
                )
                plt.title('Placements Share by Industry Sector', fontsize=11, fontweight='bold', color='#1E3A8A', pad=15)
                st.pyplot(fig)
            else:
                st.info("No industry distribution data available.")

        st.markdown("#### 📋 Corporate Placement Stats Ledger")
        df_company_stats = db_helper.run_query("SELECT * FROM v_company_hiring_stats ORDER BY offers_accepted DESC")
        st.dataframe(df_company_stats, use_container_width=True)

        # Download report
        csv_buffer_comp = io.StringIO()
        df_company_stats.to_csv(csv_buffer_comp, index=False)
        st.download_button(
            label="📥 Export Recruiter Report to CSV",
            data=csv_buffer_comp.getvalue(),
            file_name="corporate_hiring_performance.csv",
            mime="text/csv"
        )

    # ==========================================
    # TAB 4: STUDENT PROFILE SEARCH
    # ==========================================
    with tab_students:
        st.markdown("### 🔍 Student Directory & Consolidated Profile Search")
        
        search_col1, search_col2 = st.columns([1, 3])
        
        with search_col1:
            st.markdown("#### Filters")
            # Select department filter
            df_depts_list = db_helper.run_query("SELECT dept_id, dept_code FROM departments")
            dept_options = {"All Departments": None}
            for _, row in df_depts_list.iterrows():
                dept_options[row['dept_code']] = row['dept_id']
            
            sel_dept = st.selectbox("Department", options=list(dept_options.keys()))
            
            # Select Placement Status filter
            sel_status = st.selectbox("Placement Status", options=["All Statuses", "Active", "Placed", "Opted Out"])
            
            # Text query search (ID or Name)
            text_query = st.text_input("Search Name or Student ID")

        with search_col2:
            st.markdown("#### Student Directory Matches")
            
            # Construct dynamic query
            base_query = """
                SELECT 
                    s.student_id, 
                    CONCAT(s.first_name, ' ', s.last_name) AS student_name,
                    s.email,
                    d.dept_code AS department,
                    s.cgpa,
                    s.active_backlogs,
                    s.status
                FROM students s
                INNER JOIN departments d ON s.dept_id = d.dept_id
                WHERE 1=1
            """
            params = []
            
            if dept_options[sel_dept] is not None:
                base_query += " AND s.dept_id = %s"
                params.append(dept_options[sel_dept])
                
            if sel_status != "All Statuses":
                base_query += " AND s.status = %s"
                params.append(sel_status)
                
            if text_query.strip():
                base_query += " AND (CONCAT(s.first_name, ' ', s.last_name) LIKE %s OR CAST(s.student_id AS CHAR) = %s)"
                params.append(f"%{text_query.strip()}%")
                params.append(text_query.strip())
                
            base_query += " ORDER BY s.cgpa DESC LIMIT 100"
            
            df_search_results = db_helper.run_query(base_query, params)
            
            if not df_search_results.empty:
                st.dataframe(df_search_results, use_container_width=True)
                
                # Select a student to view full details
                student_names_map = {f"ID {row['student_id']}: {row['student_name']}": row['student_id'] for _, row in df_search_results.iterrows()}
                selected_student_str = st.selectbox("👉 Select a student below to construct their full profile report:", options=list(student_names_map.keys()))
                
                selected_student_id = student_names_map[selected_student_str]
            else:
                st.warning("No students matched your search criteria.")
                selected_student_id = None
                
        # Full Student profile detail card section
        if selected_student_id:
            st.write("---")
            st.markdown(f"### 🪪 Student Placement Dossier: Student ID #{selected_student_id}")
            
            with st.spinner("Compiling academic record and interview history..."):
                # 1. Fetch student info
                df_stud_info = db_helper.run_query("""
                    SELECT s.*, d.dept_name 
                    FROM students s 
                    INNER JOIN departments d ON s.dept_id = d.dept_id 
                    WHERE s.student_id = %s
                """, [selected_student_id])
                
                # 2. Fetch skills
                df_stud_skills = db_helper.run_query("""
                    SELECT sk.skill_name, sk.category 
                    FROM skills sk
                    INNER JOIN student_skills ss ON sk.skill_id = ss.skill_id
                    WHERE ss.student_id = %s
                """, [selected_student_id])
                
                # 3. Fetch certifications
                df_stud_certs = db_helper.run_query("""
                    SELECT cert_name, issuing_authority, issue_date, expiry_date 
                    FROM certifications 
                    WHERE student_id = %s
                """, [selected_student_id])
                
                # 4. Fetch applications & interviews
                df_stud_apps = db_helper.run_query("""
                    SELECT 
                        a.application_id, 
                        c.company_name, 
                        j.job_title, 
                        j.package_lpa,
                        a.application_date, 
                        a.application_status
                    FROM applications a
                    INNER JOIN job_roles j ON a.job_id = j.job_id
                    INNER JOIN companies c ON j.company_id = c.company_id
                    WHERE a.student_id = %s
                    ORDER BY a.application_date DESC
                """, [selected_student_id])

            if not df_stud_info.empty:
                info = df_stud_info.iloc[0]
                
                # Setup structure
                prof_col1, prof_col2 = st.columns([1, 1])
                
                with prof_col1:
                    st.markdown("#### 🎓 Academic Profile")
                    st.write(f"**Full Name:** {info['first_name']} {info['last_name']}")
                    st.write(f"**Department:** {info['dept_name']} ({info['email']})")
                    st.write(f"**Contact:** Phone: {info['phone']} | Gender: {info['gender']}")
                    st.write(f"**Academic Metrics:** CGPA: **{info['cgpa']}** | 10th: {info['tenth_percentage']}% | 12th: {info['twelfth_percentage']}%")
                    st.write(f"**Backlog Status:** Active: `{info['active_backlogs']}` | History: `{info['total_backlogs']}`")
                    st.write(f"**Graduation Year:** {info['graduation_year']} | Status: `{info['status']}`")
                    
                    st.markdown("#### 🛠️ Technical & Soft Skills")
                    if not df_stud_skills.empty:
                        tech_skills = df_stud_skills[df_stud_skills['category'] == 'Technical']['skill_name'].tolist()
                        soft_skills = df_stud_skills[df_stud_skills['category'] == 'Soft Skill']['skill_name'].tolist()
                        anal_skills = df_stud_skills[df_stud_skills['category'] == 'Analytical']['skill_name'].tolist()
                        
                        st.write(f"**Technical:** {', '.join(tech_skills) if tech_skills else 'None'}")
                        st.write(f"**Analytical:** {', '.join(anal_skills) if anal_skills else 'None'}")
                        st.write(f"**Soft Skills:** {', '.join(soft_skills) if soft_skills else 'None'}")
                    else:
                        st.write("No skills logged.")

                with prof_col2:
                    st.markdown("#### 📜 Professional Certifications")
                    if not df_stud_certs.empty:
                        for _, row in df_stud_certs.iterrows():
                            exp = f" | Exp: {row['expiry_date']}" if row['expiry_date'] else " | No Expiry"
                            st.write(f"• **{row['cert_name']}** ({row['issuing_authority']}) | Issued: {row['issue_date']}{exp}")
                    else:
                        st.write("No professional certifications logged.")

                st.markdown("#### 📁 Applications Ledger & Interview History")
                if not df_stud_apps.empty:
                    for _, app_row in df_stud_apps.iterrows():
                        # Get interviews for this application
                        df_app_interviews = db_helper.run_query("""
                            SELECT round_number, round_name, round_date, round_status, feedback
                            FROM interview_rounds
                            WHERE application_id = %s
                            ORDER BY round_number ASC
                        """, [app_row['application_id']])
                        
                        # Set color indicator for application status
                        status_color = {
                            "Offered": "🟢",
                            "Applied": "🔵",
                            "Shortlisted": "🟡",
                            "Rejected": "🔴",
                            "Withdrawn": "⚪"
                        }.get(app_row['application_status'], "⚪")
                        
                        expander_title = f"{status_color} **{app_row['company_name']}** - {app_row['job_title']} ({app_row['package_lpa']} LPA) | Applied on {app_row['application_date']} | Status: `{app_row['application_status']}`"
                        
                        with st.expander(expander_title):
                            if not df_app_interviews.empty:
                                for _, r_row in df_app_interviews.iterrows():
                                    r_status = "✅ Cleared" if r_row['round_status'] == 'Cleared' else "❌ Failed" if r_row['round_status'] == 'Failed' else "⏳ Scheduled"
                                    st.write(f"• **Round {r_row['round_number']}: {r_row['round_name']}** ({r_row['round_date']}) - {r_status}")
                                    st.write(f"  *Feedback:* {r_row['feedback']}")
                            else:
                                st.write("No interview rounds scheduled yet.")
                else:
                    st.write("This student has not submitted any job applications yet.")

    # ==========================================
    # TAB 5: ELIGIBILITY & ADMIN (STORED PROCS)
    # ==========================================
    with tab_admin:
        st.markdown("### ⚡ Stored Procedures & Transaction Control Panel")
        
        proc_subtab1, proc_subtab2 = st.tabs([
            "🔎 Real-time Student Eligibility Model (sp_get_eligible_students)",
            "💼 Transactional Offer Acceptance (sp_record_placement_acceptance)"
        ])
        
        # 1. Eligibility Stored Procedure Tab
        with proc_subtab1:
            st.markdown("#### Evaluate Student Eligibility for Job Roles")
            st.write("This tool calls the stored procedure `sp_get_eligible_students` which dynamically reads a job's CGPA and backlog criteria, and filters candidates from the database.")
            
            # Select job role
            df_jobs_list = db_helper.run_query("""
                SELECT j.job_id, c.company_name, j.job_title, j.package_lpa, j.eligibility_min_cgpa, j.eligibility_max_backlogs
                FROM job_roles j
                INNER JOIN companies c ON j.company_id = c.company_id
                WHERE j.job_status = 'Open'
                ORDER BY c.company_name, j.job_title
            """)
            
            if not df_jobs_list.empty:
                job_names_map = {
                    f"{row['company_name']} - {row['job_title']} ({row['package_lpa']} LPA) | Min CGPA: {row['eligibility_min_cgpa']}, Max Backlogs: {row['eligibility_max_backlogs']}": row['job_id']
                    for _, row in df_jobs_list.iterrows()
                }
                sel_job_str = st.selectbox("Select Open Job Role", options=list(job_names_map.keys()))
                sel_job_id = job_names_map[sel_job_str]
                
                if st.button("🔍 Execute sp_get_eligible_students"):
                    with st.spinner("Calling database stored procedure..."):
                        df_eligible = db_helper.get_eligible_students_proc(sel_job_id)
                        
                    if not df_eligible.empty:
                        st.success(f"Found {len(df_eligible)} active students who meet all academic criteria!")
                        st.dataframe(df_eligible, use_container_width=True)
                    else:
                        st.warning("No active students meet the eligibility criteria for this job.")
            else:
                st.info("No open job roles available.")
                
        # 2. Transaction Offer Acceptance Stored Procedure Tab
        with proc_subtab2:
            st.markdown("#### Process Offer Acceptance Transaction")
            st.write("This administrator tool calls the stored procedure `sp_record_placement_acceptance`. It executes a **MySQL Transaction** which ensures that three operations succeed or fail together:")
            st.info("""
            1. The specific offer status in `placement_offers` becomes **'Accepted'**.
            2. The student's status in `students` changes to **'Placed'**.
            3. All other active applications of this student in `applications` are marked as **'Withdrawn'** (retaining historical rejections or offers).
            """)
            
            # Load pending offers
            df_pending_offers = db_helper.run_query("""
                SELECT 
                    o.offer_id,
                    s.student_id,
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
                WHERE o.acceptance_status = 'Pending'
                ORDER BY o.offer_id ASC
            """)
            
            if not df_pending_offers.empty:
                offer_names_map = {
                    f"Offer #{row['offer_id']} | Student: {row['student_name']} (ID {row['student_id']}) | Co: {row['company_name']} ({row['package_lpa']} LPA)": row['offer_id']
                    for _, row in df_pending_offers.iterrows()
                }
                
                sel_offer_str = st.selectbox("Select Pending Offer to Process", options=list(offer_names_map.keys()))
                sel_offer_id = offer_names_map[sel_offer_str]
                
                if st.button("🚀 Commit Offer Acceptance Transaction"):
                    with st.spinner("Executing transaction inside database..."):
                        success, status_msg = db_helper.record_placement_acceptance_proc(sel_offer_id)
                        
                    if success:
                        st.success(status_msg)
                        # Force refresh by clearing cache or letting user click button
                        st.button("🔄 Refresh Dashboard Data")
                    else:
                        st.error(f"Transaction failed: {status_msg}")
            else:
                st.success("🎉 All placement offers have been processed! No pending offers remain.")
else:
    st.warning("Please configure your database connection parameters in the sidebar to load the analytics dashboard.")
