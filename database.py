
import sqlite3
from datetime import datetime

DB_NAME = "placement_assistant.db"


# DATABASE CONNECTION
def get_connection():
    return sqlite3.connect(DB_NAME)


# CREATE DATABASE TABLES
def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    # Students Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE,
            department TEXT,
            cgpa REAL,
            skills TEXT,
            resume_path TEXT
        )
    """)

    # Companies Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS companies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company_name TEXT NOT NULL,
            job_role TEXT,
            package REAL,
            eligibility_cgpa REAL,
            required_skills TEXT
        )
    """)

    # Applications Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            company_id INTEGER,
            status TEXT DEFAULT 'Applied',
            applied_date TEXT,
            FOREIGN KEY(student_id) REFERENCES students(id),
            FOREIGN KEY(company_id) REFERENCES companies(id)
        )
    """)

    conn.commit()
    conn.close()


# REGISTER STUDENT
def register_student(name, email, department, cgpa, skills, resume_path=""):
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO students
            (name, email, department, cgpa, skills, resume_path)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (name, email, department, cgpa, skills, resume_path))

        conn.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        conn.close()


# GET ALL STUDENTS
def get_all_students():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students")
    data = cursor.fetchall()

    conn.close()
    return data


# ADD COMPANY
def add_company(company_name, job_role, package,
                eligibility_cgpa, required_skills):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO companies
        (company_name, job_role, package,
         eligibility_cgpa, required_skills)
        VALUES (?, ?, ?, ?, ?)
    """, (company_name, job_role, package,
          eligibility_cgpa, required_skills))

    conn.commit()
    conn.close()


# GET ALL COMPANIES
def get_all_companies():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM companies")
    data = cursor.fetchall()

    conn.close()
    return data


# APPLY FOR JOB
def apply_job(student_id, company_id):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO applications
        (student_id, company_id, status, applied_date)
        VALUES (?, ?, ?, ?)
    """, (
        student_id,
        company_id,
        "Applied",
        datetime.now().strftime("%Y-%m-%d")
    ))

    conn.commit()
    conn.close()


# GET ALL APPLICATIONS
def get_all_applications():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            applications.id,
            students.name,
            companies.company_name,
            companies.job_role,
            applications.status,
            applications.applied_date
        FROM applications
        JOIN students
        ON applications.student_id = students.id
        JOIN companies
        ON applications.company_id = companies.id
    """)

    data = cursor.fetchall()

    conn.close()
    return data


# UPDATE APPLICATION STATUS
def update_application_status(application_id, new_status):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE applications
        SET status = ?
        WHERE id = ?
    """, (new_status, application_id))

    conn.commit()
    conn.close()
