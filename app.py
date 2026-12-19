
import streamlit as st
import pandas as pd
import plotly.express as px
import os
import re
import io

import PyPDF2
from docx import Document

from database import (
    create_tables,
    register_student,
    get_all_students,
    add_company,
    get_all_companies,
    apply_job,
    get_all_applications,
    update_application_status
)

# ==========================
# HELPER FUNCTIONS
# ==========================

def extract_resume_text(uploaded_file):

    file_bytes = uploaded_file.getvalue()

    if uploaded_file.name.lower().endswith(".pdf"):

        reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))

        text = ""

        for page in reader.pages:
            text += page.extract_text() or ""

        return text

    elif uploaded_file.name.lower().endswith(".docx"):

        document = Document(io.BytesIO(file_bytes))

        return "\n".join(
            paragraph.text for paragraph in document.paragraphs
        )

    return ""


def detect_skills(text):

    skill_list = [
        "Python", "Java", "C", "C++", "SQL",
        "HTML", "CSS", "JavaScript",
        "React", "Machine Learning",
        "Artificial Intelligence", "Data Science",
        "Data Structures", "OOP",
        "Django", "Flask", "Streamlit",
        "Power BI", "Excel", "Git",
        "RAG", "Prompt Engineering",
        "Deep Learning", "Cloud Computing"
    ]

    found = []

    for skill in skill_list:

        if skill.lower() in text.lower():
            found.append(skill)

    return found


def calculate_resume_score(text, skills):

    score = 0
    text_lower = text.lower()

    checks = {
        "Contact Information": bool(
            re.search(r'[\w.+-]+@[\w.-]+\.\w+', text)
        ),
        "Education": any(
            word in text_lower
            for word in ["education", "b.tech", "degree", "college"]
        ),
        "Projects": "project" in text_lower,
        "Experience": any(
            word in text_lower
            for word in ["experience", "internship"]
        ),
        "Skills": len(skills) >= 3,
        "Achievements": any(
            word in text_lower
            for word in ["achievement", "certification", "award"]
        )
    }

    score = sum(20 if value else 0 for value in checks.values())

    return score, checks


# ==========================
# PAGE CONFIGURATION
# ==========================

st.set_page_config(
    page_title="Placement Cell Assistant",
    page_icon="🎓",
    layout="wide"
)

create_tables()
os.makedirs("resumes", exist_ok=True)

# ==========================
# SESSION STATE
# ==========================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "role" not in st.session_state:
    st.session_state.role = ""

if "email" not in st.session_state:
    st.session_state.email = ""

# ==========================
# TITLE
# ==========================

st.title("🎓 Placement Cell Assistant")
st.caption("Smart College Placement Management System")

# ==========================
# REGISTRATION AND LOGIN
# ==========================

if not st.session_state.logged_in:

    choice = st.sidebar.radio(
        "Navigation",
        ["Student Registration", "Login"]
    )

    if choice == "Student Registration":

        st.header("👨‍🎓 Student Registration")

        with st.form("registration"):

            name = st.text_input("Full Name")
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")

            department = st.selectbox(
                "Department",
                ["CSE", "ECE", "EEE", "IT", "MECH", "CIVIL"]
            )

            cgpa = st.number_input(
                "CGPA",
                min_value=0.0,
                max_value=10.0,
                step=0.1
            )

            skills = st.text_area("Skills")

            submit = st.form_submit_button("Register")

            if submit:

                if name.strip() and email.strip() and password:

                    try:
                        register_student(
                            name.strip(),
                            email.strip(),
                            password,
                            department,
                            cgpa,
                            skills
                        )

                        st.success(
                            "Registration successful! Please login."
                        )

                    except Exception:
                        st.error(
                            "Registration failed. Email may already exist."
                        )

                else:
                    st.warning("Please fill all required fields.")

    elif choice == "Login":

        st.header("🔐 Login")

        role = st.selectbox(
            "Login As",
            ["Student", "Admin"]
        )

        email = st.text_input("Email / Username")
        password = st.text_input("Password", type="password")

        if st.button("Login"):

            if role == "Admin":

                if email == "admin" and password == "admin123":

                    st.session_state.logged_in = True
                    st.session_state.role = "Admin"
                    st.session_state.email = "admin"

                    st.rerun()

                else:
                    st.error("Invalid admin credentials.")

            else:

                students = get_all_students()

                student = next(
                    (
                        s for s in students
                        if s[2] == email.strip()
                        and s[3] == password
                    ),
                    None
                )

                if student:

                    st.session_state.logged_in = True
                    st.session_state.role = "Student"
                    st.session_state.email = email.strip()

                    st.rerun()

                else:
                    st.error("Invalid student email or password.")

# ==========================
# LOGGED-IN DASHBOARD
# ==========================

else:

    st.sidebar.success(
        "Logged in as " + st.session_state.role
    )

    if st.sidebar.button("Logout"):

        st.session_state.logged_in = False
        st.session_state.role = ""
        st.session_state.email = ""

        st.rerun()

    # ==========================
    # ADMIN DASHBOARD
    # ==========================

    if st.session_state.role == "Admin":

        page = st.sidebar.radio(
            "Admin Menu",
            [
                "Dashboard",
                "View Students",
                "Add Company",
                "Manage Applications",
                "Placement Analytics"
            ]
        )

        students = get_all_students()
        companies = get_all_companies()
        applications = get_all_applications()

        if page == "Dashboard":

            st.header("🏢 Admin Dashboard")
            st.subheader("Placement Overview")

            selected = sum(1 for a in applications if a[3] == "Selected")
            pending = sum(1 for a in applications if a[3] == "Applied")
            rejected = sum(1 for a in applications if a[3] == "Rejected")
            shortlisted = sum(1 for a in applications if a[3] == "Shortlisted")

            c1, c2, c3 = st.columns(3)

            c1.metric("Total Students", len(students))
            c2.metric("Total Companies", len(companies))
            c3.metric("Total Applications", len(applications))

            c4, c5, c6 = st.columns(3)

            c4.metric("Selected", selected)
            c5.metric("Pending", pending)
            c6.metric("Rejected", rejected)

            st.metric("Shortlisted Applications", shortlisted)

            st.divider()

            st.info("Welcome to the Placement Officer Dashboard!")

            st.subheader("👨‍🎓 Recent Registered Students")

            if students:

                df = pd.DataFrame(
                    students,
                    columns=[
                        "ID", "Name", "Email",
                        "Password", "Department", "CGPA", "Skills"
                    ]
                )

                st.dataframe(
                    df[["Name", "Email", "Department", "CGPA"]],
                    use_container_width=True
                )

            else:
                st.info("No students registered yet.")

        elif page == "View Students":

            st.header("👨‍🎓 Registered Students")

            if students:

                df = pd.DataFrame(
                    students,
                    columns=[
                        "ID", "Name", "Email",
                        "Password", "Department", "CGPA", "Skills"
                    ]
                )

                st.dataframe(
                    df.drop(columns=["Password"]),
                    use_container_width=True
                )

            else:
                st.warning("No students registered yet.")

        elif page == "Add Company":

            st.header("🏢 Add Company")

            with st.form("company_form"):

                name = st.text_input("Company Name")
                job = st.text_input("Job Role")

                cgpa = st.number_input(
                    "Minimum CGPA",
                    min_value=0.0,
                    max_value=10.0,
                    step=0.1
                )

                package = st.number_input(
                    "Package (LPA)",
                    min_value=0.0,
                    step=0.5
                )

                skills = st.text_area("Required Skills")

                submit = st.form_submit_button("Add Company")

                if submit:

                    if name.strip() and job.strip():

                        add_company(
                            name.strip(),
                            job.strip(),
                            cgpa,
                            package,
                            skills
                        )

                        st.success("Company added successfully!")
                        st.rerun()

                    else:
                        st.warning("Enter company name and job role.")

            st.subheader("Available Companies")

            for company in companies:

                with st.container(border=True):

                    st.subheader(company[1])
                    st.write("Role:", company[2])
                    st.write("Minimum CGPA:", company[3])
                    st.write("Package:", company[4], "LPA")
                    st.write("Required Skills:", company[5])

        elif page == "Manage Applications":

            st.header("📋 Manage Applications")

            if applications:

                for app in applications:

                    st.write(
                        f"Application #{app[0]} | "
                        f"{app[1]} | {app[2]} | {app[3]}"
                    )

                    new_status = st.selectbox(
                        "Update Status",
                        ["Applied", "Shortlisted", "Selected", "Rejected"],
                        key=f"status_{app[0]}"
                    )

                    if st.button("Update", key=f"update_{app[0]}"):

                        update_application_status(app[0], new_status)

                        st.success("Status updated!")
                        st.rerun()

                    st.divider()

            else:
                st.info("No applications received yet.")

        elif page == "Placement Analytics":

            st.header("📊 Placement Analytics")

            selected_count = sum(
                1 for a in applications if a[3] == "Selected"
            )

            c1, c2 = st.columns(2)

            c1.metric("Total Students", len(students))
            c2.metric("Selected Applications", selected_count)

            if applications:

                df = pd.DataFrame(
                    applications,
                    columns=["ID", "Student Email", "Company", "Status"]
                )

                fig = px.pie(
                    df,
                    names="Status",
                    title="Application Status Distribution"
                )

                st.plotly_chart(fig, use_container_width=True)

            else:
                st.info("No application data available.")

    # ==========================
    # STUDENT DASHBOARD
    # ==========================

    elif st.session_state.role == "Student":

        students = get_all_students()

        student = next(
            (
                s for s in students
                if s[2] == st.session_state.email
            ),
            None
        )

        if student is None:

            st.error("Student account not found.")

        else:

            page = st.sidebar.radio(
                "Student Menu",
                [
                    "My Dashboard",
                    "Available Jobs",
                    "Eligibility Checker",
                    "Apply for Jobs",
                    "My Applications",
                    "Resume Upload",
                    "Resume Analysis",
                    "Interview Preparation"
                ]
            )

            # ==========================
            # MY DASHBOARD
            # ==========================

            if page == "My Dashboard":

                st.header("👨‍🎓 Student Dashboard")
                st.subheader("Welcome, " + student[1])

                my_apps = [
                    a for a in get_all_applications()
                    if a[1] == student[2]
                ]

                c1, c2, c3 = st.columns(3)

                c1.metric("Department", student[4])
                c2.metric("CGPA", student[5])
                c3.metric("Applications", len(my_apps))

                st.write("**Email:**", student[2])
                st.write("**Skills:**", student[6])

            # ==========================
            # AVAILABLE JOBS
            # ==========================

            elif page == "Available Jobs":

                st.header("💼 Available Jobs")

                if companies:

                    for company in companies:

                        with st.container(border=True):

                            st.subheader(company[1])
                            st.write("Role:", company[2])
                            st.write("Minimum CGPA:", company[3])
                            st.write("Package:", company[4], "LPA")
                            st.write("Required Skills:", company[5])

                else:
                    st.info("No job opportunities available yet.")

            # ==========================
            # ELIGIBILITY CHECKER
            # ==========================

            elif page == "Eligibility Checker":

                st.header("✅ Eligibility Checker")

                if companies:

                    selected_company = st.selectbox(
                        "Select Company",
                        range(len(companies)),
                        format_func=lambda i:
                            companies[i][1] + " - " + companies[i][2]
                    )

                    company = companies[selected_company]

                    if st.button("Check Eligibility"):

                        if student[5] >= company[3]:
                            st.success("You are eligible based on CGPA!")
                        else:
                            st.error("You do not meet the CGPA requirement.")

                        st.write("Your CGPA:", student[5])
                        st.write("Required CGPA:", company[3])

                else:
                    st.info("No companies added yet.")

            # ==========================
            # APPLY FOR JOBS
            # ==========================

            elif page == "Apply for Jobs":

                st.header("📝 Apply for Jobs")

                if companies:

                    selected_company = st.selectbox(
                        "Choose Company",
                        range(len(companies)),
                        format_func=lambda i:
                            companies[i][1] + " - " + companies[i][2]
                    )

                    company = companies[selected_company]

                    if st.button("Submit Application"):

                        if student[5] >= company[3]:

                            existing = [
                                a for a in get_all_applications()
                                if a[1] == student[2]
                                and a[2] == company[1]
                            ]

                            if existing:
                                st.warning("You already applied to this company.")

                            else:

                                apply_job(student[2], company[1])

                                st.success("Application submitted successfully!")
                                st.rerun()

                        else:
                            st.error("You are not eligible for this company.")

                else:
                    st.info("No companies available.")

            # ==========================
            # MY APPLICATIONS
            # ==========================

            elif page == "My Applications":

                st.header("📋 My Applications")

                my_apps = [
                    a for a in get_all_applications()
                    if a[1] == student[2]
                ]

                if my_apps:

                    df = pd.DataFrame(
                        my_apps,
                        columns=["ID", "Email", "Company", "Status"]
                    )

                    st.dataframe(
                        df[["Company", "Status"]],
                        use_container_width=True
                    )

                else:
                    st.info("You have not applied for any jobs.")

            # ==========================
            # RESUME UPLOAD
            # ==========================

            elif page == "Resume Upload":

                st.header("📄 Resume Upload")

                uploaded = st.file_uploader(
                    "Upload your resume",
                    type=["pdf", "docx"],
                    key="resume_upload"
                )

                if uploaded:

                    st.write("Selected File:", uploaded.name)

                    if st.button("Save Resume"):

                        filename = (
                            str(student[0]) + "_"
                            + student[1].replace(" ", "_")
                            + "_" + os.path.basename(uploaded.name)
                        )

                        file_path = os.path.join("resumes", filename)

                        with open(file_path, "wb") as f:
                            f.write(uploaded.getvalue())

                        st.session_state[
                            f"saved_resume_{student[0]}"
                        ] = filename

                        st.success("Resume uploaded successfully!")
                        st.info("Now open Resume Analysis from the Student Menu.")

            # ==========================
            # RESUME ANALYSIS
            # ==========================

            elif page == "Resume Analysis":

                st.header("🤖 AI-Based Resume Analysis")

                uploaded = st.file_uploader(
                    "Upload your PDF or DOCX resume for analysis",
                    type=["pdf", "docx"],
                    key="analysis_upload"
                )

                if uploaded and st.button("Analyze Resume"):

                    try:

                        resume_text = extract_resume_text(uploaded)

                        if not resume_text.strip():

                            st.error(
                                "No readable text found. "
                                "Please upload a text-based PDF or DOCX."
                            )

                        else:

                            skills = detect_skills(resume_text)

                            score, checks = calculate_resume_score(
                                resume_text, skills
                            )

                            email_match = re.search(
                                r'[\w.+-]+@[\w.-]+\.\w+',
                                resume_text
                            )

                            phone_match = re.search(
                                r'(?<!\d)(?:\+91[- ]?)?[6-9]\d{9}(?!\d)',
                                resume_text
                            )

                            st.session_state[
                                f"analysis_{student[0]}"
                            ] = {
                                "text": resume_text,
                                "skills": skills,
                                "score": score,
                                "checks": checks,
                                "email": email_match.group(0) if email_match else "Not Found",
                                "phone": phone_match.group(0) if phone_match else "Not Found"
                            }

                            st.success("Resume analyzed successfully!")

                    except Exception as e:

                        st.error(f"Resume analysis failed: {e}")

                # DISPLAY ANALYSIS RESULT

                result = st.session_state.get(
                    f"analysis_{student[0]}"
                )

                if result:

                    st.divider()

                    st.subheader("📊 Resume Score")

                    st.metric(
                        "Resume Completeness Score",
                        f"{result['score']}/100"
                    )

                    st.progress(result["score"] / 100)

                    st.caption(
                        "This is a simple project-based completeness score, "
                        "not an industry-standard hiring score."
                    )

                    c1, c2 = st.columns(2)

                    with c1:
                        st.write("**Student Name:**", student[1])
                        st.write("**Email:**", result["email"])

                    with c2:
                        st.write("**Phone:**", result["phone"])
                        st.write("**Department:**", student[4])

                    st.divider()

                    st.subheader("💻 Detected Skills")

                    if result["skills"]:

                        st.success(
                            ", ".join(result["skills"])
                        )

                        st.write(
                            "Total Detected Skills:",
                            len(result["skills"])
                        )

                    else:
                        st.warning("No matching skills detected.")

                    st.divider()

                    st.subheader("📋 Resume Checklist")

                    for item, status in result["checks"].items():

                        if status:
                            st.success(f"✓ {item} found")
                        else:
                            st.warning(f"⚠ {item} missing or not detected")

                    st.divider()

                    st.subheader("🎯 Suggested Skills to Improve")

                    suggested_skills = [
                        "Python",
                        "Java",
                        "SQL",
                        "Data Structures",
                        "Communication",
                        "Problem Solving",
                        "Projects"
                    ]

                    missing = [
                        skill for skill in suggested_skills
                        if skill.lower() not in result["text"].lower()
                    ]

                    if missing:

                        for skill in missing:
                            st.write("•", skill)

                    else:
                        st.success("All listed suggestions were detected.")

                    st.divider()

                    st.subheader("🏢 Placement Recommendations")

                    matched_companies = []

                    for company in get_all_companies():

                        required = [
                            s.strip().lower()
                            for s in str(company[5]).split(",")
                            if s.strip()
                        ]

                        detected = [
                            s.lower() for s in result["skills"]
                        ]

                        matching = [
                            s for s in required
                            if s in detected
                        ]

                        if student[5] >= company[3]:

                            matched_companies.append(
                                (company, matching, required)
                            )

                    if matched_companies:

                        for company, matching, required in matched_companies:

                            with st.container(border=True):

                                st.subheader(company[1])
                                st.write("**Role:**", company[2])
                                st.write("**Package:**", company[4], "LPA")
                                st.write(
                                    "**Matching Skills:**",
                                    ", ".join(matching) if matching else "No matching skills detected"
                                )

                                missing_company_skills = [
                                    s for s in required
                                    if s not in [
                                        x.lower() for x in result["skills"]
                                    ]
                                ]

                                st.write(
                                    "**Skills to Improve:**",
                                    ", ".join(missing_company_skills)
                                    if missing_company_skills
                                    else "No listed skill gaps detected"
                                )

                    else:
                        st.info(
                            "No companies currently match your CGPA requirement."
                        )

                    st.divider()

                    with st.expander("📄 View Extracted Resume Text"):

                        st.text_area(
                            "Resume Content",
                            result["text"],
                            height=300
                        )

            # ==========================
            # INTERVIEW PREPARATION
            # ==========================

            elif page == "Interview Preparation":

                st.header("🤖 Interview Preparation")

                topic = st.selectbox(
                    "Choose Topic",
                    [
                        "Python",
                        "Java",
                        "SQL",
                        "HR",
                        "Data Structures"
                    ]
                )

                questions = {

                    "Python": [
                        "What is Python?",
                        "Explain lists and tuples.",
                        "What is OOP?",
                        "What are functions?",
                        "Explain exception handling."
                    ],

                    "Java": [
                        "What is JVM?",
                        "Explain inheritance.",
                        "What is polymorphism?",
                        "What is an interface?",
                        "What is a constructor?"
                    ],

                    "SQL": [
                        "What is a primary key?",
                        "Explain joins.",
                        "What is normalization?",
                        "What is a foreign key?",
                        "Explain GROUP BY."
                    ],

                    "HR": [
                        "Tell me about yourself.",
                        "What are your strengths?",
                        "Why should we hire you?",
                        "What are your career goals?",
                        "How do you handle challenges?"
                    ],

                    "Data Structures": [
                        "What is an array?",
                        "Explain stack and queue.",
                        "What is a linked list?",
                        "What is binary search?",
                        "Explain time complexity."
                    ]
                }

                if st.button("Generate Questions"):

                    for i, q in enumerate(questions[topic], 1):
                        st.write(f"**{i}. {q}**")

