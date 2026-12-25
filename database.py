import os
import sqlite3
from werkzeug.security import generate_password_hash

DB_PATH = os.path.join(os.path.dirname(__file__), "bright_tutor.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

TEACHERS = [
    ('Sir Tariq Mehmood', 'Math', 10, 'O/A Levels, Calculus, Algebra & Trigonometry Specialist', 7000, '4:00 PM to 8:00 PM', 2.0, 'Both (Online & Physical)', 'Cambridge (O/A Levels, IGCSE), Karachi Board (SSC/HSC), and Federal Board', 'Gulshan-e-Iqbal, Johar, PECHS & Online', '0311-7654321', 'tariqmehmood@brighttutor.com'),
    ('Engr. Farhan Siddiqui', 'Physics', 8, 'Mechanics, Electromagnetism, Quantum Physics & Numerical Solving', 6500, '5:00 PM to 9:00 PM', 2.0, 'Both (Online & Physical)', 'Federal Board, Karachi Board (Matric / Inter), and Cambridge GCE O/A Levels', 'North Nazimabad, Gulberg, FB Area & Online', '0322-7654321', 'farhansiddiqui@brighttutor.com'),
    ('Dr. Ayesha Khan', 'Chemistry', 7, 'Organic Chemistry, Inorganic Chemistry & Chemical Equations', 6000, '3:00 PM to 7:00 PM', 2.0, 'Online', 'Cambridge (IGCSE / O / A Level) and Sindh Board / Karachi Board', 'Online (Across Pakistan and Gulf Students)', '0333-7654321', 'ayeshakhan@brighttutor.com'),
    ('Dr. Zainab Bilal', 'Biology', 9, 'MCAT / MDCAT Preparation, Human Anatomy, Physiology & Genetics', 6500, '4:00 PM to 8:00 PM', 2.0, 'Physical', 'Karachi Board (Matric / Pre-Medical Inter), AKU-EB, and Cambridge', 'DHA, Clifton, PECHS & Bahadurabad', '0344-7654321', 'zainabbilal@brighttutor.com'),
    ('Sir Salman Rashid', 'English', 11, 'Spoken English, Creative Essay Writing, Grammar Mastery & IELTS Prep', 5500, '6:00 PM to 10:00 PM', 2.0, 'Both (Online & Physical)', 'Cambridge O Level English Language (1123), Edexcel, and Karachi Board', 'Gulistan-e-Johar, Gulshan, Malir Cantt & Online', '0355-7654321', 'salmanrashid@brighttutor.com'),
    ('Ustadh Qari Hamza', 'Urdu / Islamiat', 12, 'Urdu Adab, Shairi, Tashreeh, Islamiat compulsory & elective, Ahadith', 4500, '3:00 PM to 6:00 PM', 1.5, 'Both (Online & Physical)', 'Karachi Board, Federal Board, and O Level Urdu (First & Second Language)', 'Nazimabad, Liaquatabad, Federal B Area & Online', '0366-7654321', 'hamza@brighttutor.com'),
    ('Sir Bilal Ahmed', 'Computer Science', 6, 'Python Programming, Web Development, Algorithm Design & Database Concepts', 8000, '6:00 PM to 10:00 PM', 2.0, 'Online', 'Cambridge O/A Level Computer Science (2210/9618), ICS Karachi & Federal Board', 'Online (Worldwide Students)', '0377-7654321', 'bilalahmed@brighttutor.com'),
    ('Qari Muhammad Usman', 'Quran / Hifz', 14, 'Hifz-ul-Quran with Tajweed, Nazra, Daily Duas & Quranic Arabic Translation', 4000, '7:00 AM to 11:00 AM & 4:00 PM to 7:00 PM', 1.0, 'Both (Online & Physical)', 'Wifaq ul Madaris Al-Arabia Standards & Universal Quran Tajweed Rules', 'All Karachi Areas & Online Worldwide', '0388-7654321', 'muhammadusman@brighttutor.com'),
]

def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL,
        full_name TEXT NOT NULL,
        email TEXT,
        phone TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    CREATE TABLE IF NOT EXISTS teachers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        full_name TEXT NOT NULL,
        subject TEXT NOT NULL,
        experience_years INTEGER NOT NULL DEFAULT 0,
        speciality TEXT,
        fees_per_month INTEGER NOT NULL DEFAULT 0,
        availability_hours TEXT NOT NULL,
        hours_per_day REAL NOT NULL DEFAULT 1.0,
        mode TEXT NOT NULL,
        syllabus TEXT NOT NULL,
        preferred_area TEXT,
        phone TEXT,
        email TEXT,
        is_verified INTEGER NOT NULL DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
    );
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        full_name TEXT NOT NULL,
        class_grade TEXT NOT NULL,
        subject_needed TEXT NOT NULL,
        area_location TEXT NOT NULL,
        mode_needed TEXT NOT NULL,
        phone_number TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
    );
    CREATE TABLE IF NOT EXISTS courses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        teacher_id INTEGER,
        default_fees INTEGER NOT NULL DEFAULT 0,
        syllabus TEXT,
        description TEXT,
        FOREIGN KEY (teacher_id) REFERENCES teachers(id) ON DELETE SET NULL
    );
    CREATE TABLE IF NOT EXISTS demo_requests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_name TEXT NOT NULL,
        student_phone TEXT NOT NULL,
        student_class TEXT,
        subject TEXT NOT NULL,
        teacher_id INTEGER,
        student_id INTEGER,
        area TEXT,
        mode TEXT,
        preferred_time TEXT,
        status TEXT NOT NULL DEFAULT 'Pending',
        tuition_confirmed INTEGER NOT NULL DEFAULT 0,
        notes TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (teacher_id) REFERENCES teachers(id) ON DELETE SET NULL,
        FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE SET NULL
    );
    CREATE TABLE IF NOT EXISTS academy_stats (
        id INTEGER PRIMARY KEY,
        total_tuitions INTEGER NOT NULL DEFAULT 47,
        head_name TEXT DEFAULT 'Sir Muhammad Rizwan',
        head_phone TEXT DEFAULT '0312-9876543',
        head_email TEXT DEFAULT 'head@brighttutor.com'
    );
    """)
    cur.execute("INSERT OR IGNORE INTO academy_stats (id, total_tuitions) VALUES (1, 47)")
    if not cur.execute("SELECT id FROM users WHERE username = 'admin'").fetchone():
        cur.execute(
            "INSERT INTO users (username, password_hash, role, full_name, email, phone) VALUES (?, ?, 'head', ?, ?, ?)",
            ('admin', generate_password_hash('Bright@Head2026'),
             'Sir Muhammad Rizwan', 'head@brighttutor.com', '0312-9876543'))
    if cur.execute("SELECT COUNT(*) FROM teachers").fetchone()[0] == 0:
        for t in TEACHERS:
            cur.execute("""INSERT INTO teachers
                (full_name, subject, experience_years, speciality, fees_per_month,
                 availability_hours, hours_per_day, mode, syllabus, preferred_area, phone, email)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""", t)
            cur.execute("""INSERT INTO courses (name, teacher_id, default_fees, syllabus, description)
                VALUES (?, ?, ?, ?, ?)""",
                (t[1], cur.lastrowid, t[4], t[8], t[3]))
    conn.commit()
    conn.close()

def get_stats():
    conn = get_db()
    row = conn.execute("SELECT * FROM academy_stats WHERE id = 1").fetchone()
    conn.close()
    return row

def increment_tuitions():
    conn = get_db()
    conn.execute("UPDATE academy_stats SET total_tuitions = total_tuitions + 1 WHERE id = 1")
    conn.commit()
    row = conn.execute("SELECT total_tuitions FROM academy_stats WHERE id = 1").fetchone()
    conn.close()
    return row[0] if row else 47