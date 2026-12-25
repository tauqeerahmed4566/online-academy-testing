import os
import json
import sqlite3
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import database

app = Flask(__name__)
app.secret_key = "bright_tutor_academy_secret_key_2026"

CHATBOT_DATA_PATH = os.path.join(os.path.dirname(__file__), "chatbot_data.json")

# Ensure DB is initialized on startup
database.init_db()

def get_chatbot_data():
    """Reads latest chatbot data from JSON file."""
    if os.path.exists(CHATBOT_DATA_PATH):
        try:
            with open(CHATBOT_DATA_PATH, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print("Error loading chatbot data:", e)
    return {}

def save_chatbot_data(data):
    """Saves updated chatbot data to JSON file."""
    try:
        with open(CHATBOT_DATA_PATH, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
        return True
    except Exception as e:
        print("Error saving chatbot data:", e)
        return False

# --- Auth Decorators ---
def login_required(role=None):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                flash("Please log in to access this page.", "warning")
                return redirect(url_for('login_select'))
            if role and session.get('role') != role:
                flash(f"Unauthorized access. Required role: {role.title()}", "danger")
                return redirect(url_for('index'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

# --- Context Processor for Global Stats & Chatbot Info ---
@app.context_processor
def inject_global_data():
    cb_data = get_chatbot_data()
    stats = database.get_stats()
    total_tuitions = stats['total_tuitions'] if stats else cb_data.get('total_tuitions_given', 47)
    return {
        'academy_name': cb_data.get('academy_name', 'Bright Tutor Academy'),
        'head_info': cb_data.get('head_of_academy', {}),
        'total_tuitions': total_tuitions,
        'demo_rule': cb_data.get('demo_rule', 'First Demo Class is FREE, after demo tuition will be confirmed.'),
        'current_user': session.get('full_name'),
        'current_role': session.get('role'),
        'is_logged_in': 'user_id' in session
    }

# --- Public Routes ---
@app.route('/')
def index():
    conn = database.get_db()
    cursor = conn.cursor()
    
    # Fetch all verified teachers and courses
    cursor.execute('''
        SELECT t.*, c.id as course_id, c.name as course_name 
        FROM teachers t
        LEFT JOIN courses c ON c.teacher_id = t.id
        WHERE t.is_verified = 1
        ORDER BY t.id ASC
    ''')
    teachers_courses = cursor.fetchall()

    cursor.execute("SELECT COUNT(*) as teacher_count FROM teachers WHERE is_verified = 1")
    teacher_count = cursor.fetchone()['teacher_count']

    cursor.execute("SELECT COUNT(*) as student_count FROM students")
    student_count = cursor.fetchone()['student_count']

    stats = database.get_stats()
    total_tuitions = stats['total_tuitions'] if stats else 47

    conn.close()
    return render_template('index.html', 
                           teachers_courses=teachers_courses, 
                           teacher_count=teacher_count,
                           student_count=student_count,
                           total_tuitions=total_tuitions)

@app.route('/courses')
def courses():
    conn = database.get_db()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT c.*, t.full_name as teacher_name, t.experience_years, t.fees_per_month, 
               t.availability_hours, t.mode, t.speciality, t.preferred_area
        FROM courses c
        JOIN teachers t ON c.teacher_id = t.id
        ORDER BY c.id ASC
    ''')
    course_list = cursor.fetchall()
    conn.close()
    return render_template('courses.html', courses=course_list)

@app.route('/search')
def search():
    query_subject = request.args.get('subject', '').strip()
    query_area = request.args.get('area', '').strip()
    query_max_fee = request.args.get('max_fee', '').strip()
    query_mode = request.args.get('mode', '').strip()

    sql = '''
        SELECT t.*, c.name as course_name 
        FROM teachers t
        LEFT JOIN courses c ON c.teacher_id = t.id
        WHERE t.is_verified = 1
    '''
    params = []

    if query_subject:
        sql += " AND (t.subject LIKE ? OR c.name LIKE ?)"
        params.extend([f"%{query_subject}%", f"%{query_subject}%"])
    if query_area:
        sql += " AND (t.preferred_area LIKE ? OR t.syllabus LIKE ?)"
        params.extend([f"%{query_area}%", f"%{query_area}%"])
    if query_max_fee and query_max_fee.isdigit():
        sql += " AND t.fees_per_month <= ?"
        params.append(int(query_max_fee))
    if query_mode and query_mode != "All":
        sql += " AND (t.mode = ? OR t.mode = 'Both (Online & Physical)' OR ? = 'Online' AND t.mode LIKE '%Online%')"
        params.extend([query_mode, query_mode])

    conn = database.get_db()
    cursor = conn.cursor()
    cursor.execute(sql, params)
    results = cursor.fetchall()
    conn.close()

    return render_template('search_results.html', 
                           results=results, 
                           query_subject=query_subject,
                           query_area=query_area,
                           query_max_fee=query_max_fee,
                           query_mode=query_mode)

@app.route('/book-demo', methods=['GET', 'POST'])
@app.route('/book_demo', methods=['GET', 'POST'])
def book_demo():
    teacher_id = request.args.get('teacher_id')
    subject = request.args.get('subject', '')

    conn = database.get_db()
    cursor = conn.cursor()

    if request.method == 'POST':
        student_name = request.form.get('student_name', '').strip()
        student_phone = request.form.get('student_phone', '').strip()
        student_class = request.form.get('student_class', '').strip()
        selected_subject = request.form.get('subject', '').strip()
        selected_teacher_id = request.form.get('teacher_id') or None
        area = request.form.get('area', '').strip()
        mode = request.form.get('mode', 'Online')
        preferred_time = request.form.get('preferred_time', '').strip()
        notes = request.form.get('notes', '').strip()

        if not student_name or not student_phone or not selected_subject:
            flash("Please fill in Student Name, Phone Number, and Subject.", "danger")
            return redirect(url_for('book_demo', teacher_id=selected_teacher_id, subject=selected_subject))

        # Check if student is logged in
        student_id = None
        if session.get('role') == 'student':
            cursor.execute("SELECT id FROM students WHERE user_id = ?", (session.get('user_id'),))
            s_row = cursor.fetchone()
            if s_row:
                student_id = s_row['id']

        # If teacher_id wasn't selected, look up teacher by subject
        if not selected_teacher_id:
            cursor.execute("SELECT id FROM teachers WHERE subject LIKE ? LIMIT 1", (f"%{selected_subject}%",))
            t_match = cursor.fetchone()
            if t_match:
                selected_teacher_id = t_match['id']

        cursor.execute('''
            INSERT INTO demo_requests (
                student_name, student_phone, student_class, subject,
                teacher_id, student_id, area, mode, preferred_time, status, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'Pending', ?)
        ''', (
            student_name, student_phone, student_class, selected_subject,
            selected_teacher_id, student_id, area, mode, preferred_time, notes
        ))
        conn.commit()
        conn.close()

        flash("Demo class booked successfully! First Demo Class is FREE, after demo tuition will be confirmed. Our tutor will contact you shortly.", "success")
        return redirect(url_for('demo_success', student_name=student_name, subject=selected_subject))

    # GET request
    cursor.execute("SELECT * FROM teachers WHERE is_verified = 1 ORDER BY id ASC")
    teachers = cursor.fetchall()
    conn.close()

    return render_template('book_demo.html', 
                           teachers=teachers, 
                           selected_teacher_id=teacher_id,
                           selected_subject=subject)

@app.route('/demo-success')
def demo_success():
    student_name = request.args.get('student_name', 'Student')
    subject = request.args.get('subject', 'Course')
    return render_template('demo_success.html', student_name=student_name, subject=subject)

# --- Authentication Routes ---
@app.route('/login')
def login_select():
    return render_template('login_select.html')

@app.route('/login/head', methods=['GET', 'POST'])
def login_head():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        conn = database.get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE (username = ? OR email = ?) AND role = 'head'", (username, username))
        user = cursor.fetchone()
        conn.close()

        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            session['full_name'] = user['full_name']
            flash(f"Welcome Head of Academy, {user['full_name']}!", "success")
            return redirect(url_for('head_dashboard'))
        else:
            flash("Invalid credentials for Head Login.", "danger")

    return render_template('login_head.html')

@app.route('/login/teacher', methods=['GET', 'POST'])
def login_teacher():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        conn = database.get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE (username = ? OR email = ?) AND role = 'teacher'", (username, username))
        user = cursor.fetchone()
        conn.close()

        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            session['full_name'] = user['full_name']
            flash(f"Welcome back, {user['full_name']}!", "success")
            return redirect(url_for('teacher_dashboard'))
        else:
            flash("Invalid username or password for Teacher.", "danger")

    return render_template('login_teacher.html')

@app.route('/login/student', methods=['GET', 'POST'])
def login_student():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        conn = database.get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE (username = ? OR email = ?) AND role = 'student'", (username, username))
        user = cursor.fetchone()
        conn.close()

        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            session['full_name'] = user['full_name']
            flash(f"Welcome back, {user['full_name']}!", "success")
            return redirect(url_for('student_dashboard'))
        else:
            flash("Invalid username or password for Student.", "danger")

    return render_template('login_student.html')

@app.route('/register/teacher', methods=['GET', 'POST'])
def register_teacher():
    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        subject = request.form.get('subject', '').strip()
        experience_years = int(request.form.get('experience_years', 0))
        speciality = request.form.get('speciality', '').strip()
        fees_per_month = int(request.form.get('fees_per_month', 0))
        availability_hours = request.form.get('availability_hours', '').strip()
        hours_per_day = float(request.form.get('hours_per_day', 1.0))
        mode = request.form.get('mode', 'Both (Online & Physical)')
        syllabus = request.form.get('syllabus', '').strip()
        preferred_area = request.form.get('preferred_area', '').strip()
        phone = request.form.get('phone', '').strip()
        email = request.form.get('email', '').strip()
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        if not full_name or not subject or not username or not password:
            flash("Full Name, Subject, Username, and Password are required.", "danger")
            return redirect(url_for('register_teacher'))

        digits = phone.replace('-', '').replace(' ', '').replace('+', '')
        if phone and not (digits.isdigit() and 10 <= len(digits) <= 13):
            flash('Phone number must contain only digits (10 to 13 digits).', 'danger')
            return redirect(url_for('register_teacher'))

        conn = database.get_db()
        cursor = conn.cursor()

        # Check existing user
        cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
        if cursor.fetchone():
            flash("Username already taken. Please choose another.", "warning")
            conn.close()
            return redirect(url_for('register_teacher'))

        # Insert user
        cursor.execute('''
            INSERT INTO users (username, password_hash, role, full_name, email, phone)
            VALUES (?, ?, 'teacher', ?, ?, ?)
        ''', (username, generate_password_hash(password), full_name, email, phone))
        user_id = cursor.lastrowid

        # Insert teacher
        cursor.execute('''
            INSERT INTO teachers (
                user_id, full_name, subject, experience_years, speciality,
                fees_per_month, availability_hours, hours_per_day, mode,
                syllabus, preferred_area, phone, email, is_verified
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
        ''', (
            user_id, full_name, subject, experience_years, speciality,
            fees_per_month, availability_hours, hours_per_day, mode,
            syllabus, preferred_area, phone, email
        ))
        teacher_id = cursor.lastrowid

        # Also add to courses if not exists
        cursor.execute("INSERT INTO courses (name, teacher_id, default_fees, syllabus, description) VALUES (?, ?, ?, ?, ?)",
                       (subject, teacher_id, fees_per_month, syllabus, speciality))

        conn.commit()
        conn.close()

        flash("Teacher registration successful! You can now log in.", "success")
        return redirect(url_for('login_teacher'))

    return render_template('register_teacher.html')

@app.route('/register/student', methods=['GET', 'POST'])
def register_student():
    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        class_grade = request.form.get('class_grade', '').strip()
        subject_needed = request.form.get('subject_needed', '').strip()
        area_location = request.form.get('area_location', '').strip()
        mode_needed = request.form.get('mode_needed', 'Online')
        phone_number = request.form.get('phone_number', '').strip()
        email = request.form.get('email', '').strip()
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        if not full_name or not class_grade or not phone_number or not username or not password:
            flash("Full Name, Class, Phone, Username and Password are required.", "danger")
            return redirect(url_for('register_student'))

        conn = database.get_db()
        cursor = conn.cursor()

        cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
        if cursor.fetchone():
            flash("Username already taken. Please choose another.", "warning")
            conn.close()
            return redirect(url_for('register_student'))

        cursor.execute('''
            INSERT INTO users (username, password_hash, role, full_name, email, phone)
            VALUES (?, ?, 'student', ?, ?, ?)
        ''', (username, generate_password_hash(password), full_name, email, phone_number))
        user_id = cursor.lastrowid

        cursor.execute('''
            INSERT INTO students (user_id, full_name, class_grade, subject_needed, area_location, mode_needed, phone_number)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (user_id, full_name, class_grade, subject_needed, area_location, mode_needed, phone_number))

        conn.commit()
        conn.close()

        flash("Student registration successful! You can now log in.", "success")
        return redirect(url_for('login_student'))

    return render_template('register_student.html')

@app.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for('index'))

# --- Head / Admin Dashboard ---
@app.route('/head/dashboard')
@login_required(role='head')
def head_dashboard():
    conn = database.get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) as teacher_count FROM teachers")
    teacher_count = cursor.fetchone()['teacher_count']

    cursor.execute("SELECT COUNT(*) as student_count FROM students")
    student_count = cursor.fetchone()['student_count']

    stats = database.get_stats()
    total_tuitions = stats['total_tuitions'] if stats else 47

    cursor.execute("SELECT COUNT(*) as pending_count FROM demo_requests WHERE status = 'Pending'")
    pending_count = cursor.fetchone()['pending_count']

    # All teachers
    cursor.execute("SELECT * FROM teachers ORDER BY id ASC")
    teachers = cursor.fetchall()

    # All demo requests with teacher and student names
    cursor.execute('''
        SELECT d.*, t.full_name as teacher_name 
        FROM demo_requests d
        LEFT JOIN teachers t ON d.teacher_id = t.id
        ORDER BY d.id DESC
    ''')
    demo_requests = cursor.fetchall()

    # Courses
    cursor.execute('''
        SELECT c.*, t.full_name as teacher_name 
        FROM courses c
        LEFT JOIN teachers t ON c.teacher_id = t.id
        ORDER BY c.id ASC
    ''')
    courses = cursor.fetchall()

    conn.close()

    cb_data = get_chatbot_data()

    return render_template('head_dashboard.html',
                           teacher_count=teacher_count,
                           student_count=student_count,
                           total_tuitions=total_tuitions,
                           pending_count=pending_count,
                           teachers=teachers,
                           demo_requests=demo_requests,
                           courses=courses,
                           cb_data=cb_data)

@app.route('/head/verify-teacher/<int:teacher_id>', methods=['POST'])
@login_required(role='head')
def verify_teacher(teacher_id):
    status = request.form.get('status', '1')
    conn = database.get_db()
    cursor = conn.cursor()
    cursor.execute("UPDATE teachers SET is_verified = ? WHERE id = ?", (int(status), teacher_id))
    conn.commit()
    conn.close()
    flash("Teacher verification status updated successfully.", "success")
    return redirect(url_for('head_dashboard'))

@app.route('/head/add-teacher', methods=['POST'])
@login_required(role='head')
def add_teacher():
    full_name = request.form.get('full_name')
    subject = request.form.get('subject')
    experience_years = int(request.form.get('experience_years', 0))
    speciality = request.form.get('speciality')
    fees_per_month = int(request.form.get('fees_per_month', 0))
    availability_hours = request.form.get('availability_hours')
    hours_per_day = float(request.form.get('hours_per_day', 1.0))
    mode = request.form.get('mode', 'Both (Online & Physical)')
    syllabus = request.form.get('syllabus')
    preferred_area = request.form.get('preferred_area', 'Karachi & Online')
    phone = request.form.get('phone', '0300-0000000')

    conn = database.get_db()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO teachers (
            full_name, subject, experience_years, speciality, fees_per_month,
            availability_hours, hours_per_day, mode, syllabus, preferred_area, phone, is_verified
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
    ''', (
        full_name, subject, experience_years, speciality, fees_per_month,
        availability_hours, hours_per_day, mode, syllabus, preferred_area, phone
    ))
    t_id = cursor.lastrowid
    cursor.execute("INSERT INTO courses (name, teacher_id, default_fees, syllabus, description) VALUES (?, ?, ?, ?, ?)",
                   (subject, t_id, fees_per_month, syllabus, speciality))
    conn.commit()
    conn.close()

    flash(f"Teacher {full_name} and course {subject} added successfully!", "success")
    return redirect(url_for('head_dashboard'))

@app.route('/head/update-fees/<int:course_id>', methods=['POST'])
@login_required(role='head')
def update_course_fees(course_id):
    new_fees = int(request.form.get('fees', 0))
    conn = database.get_db()
    cursor = conn.cursor()
    cursor.execute("UPDATE courses SET default_fees = ? WHERE id = ?", (new_fees, course_id))
    cursor.execute("SELECT teacher_id FROM courses WHERE id = ?", (course_id,))
    c = cursor.fetchone()
    if c and c['teacher_id']:
        cursor.execute("UPDATE teachers SET fees_per_month = ? WHERE id = ?", (new_fees, c['teacher_id']))
    conn.commit()
    conn.close()

    # Also update chatbot_data.json
    cb_data = get_chatbot_data()
    for course in cb_data.get('courses', []):
        if course['id'] == course_id:
            course['fees_per_month'] = new_fees
            course['fees_display'] = f"PKR {new_fees:,} / month"
            break
    save_chatbot_data(cb_data)

    flash("Course fees updated successfully in database and Chatbot!", "success")
    return redirect(url_for('head_dashboard'))

@app.route('/head/edit-chatbot-data', methods=['GET', 'POST'])
@login_required(role='head')
def edit_chatbot_data():
    if request.method == 'POST':
        head_name = request.form.get('head_name')
        head_phone = request.form.get('head_phone')
        head_email = request.form.get('head_email')
        demo_rule = request.form.get('demo_rule')
        total_tuitions = int(request.form.get('total_tuitions', 47))

        cb_data = get_chatbot_data()
        cb_data['head_of_academy']['name'] = head_name
        cb_data['head_of_academy']['phone'] = head_phone
        cb_data['head_of_academy']['email'] = head_email
        cb_data['demo_rule'] = demo_rule
        cb_data['total_tuitions_given'] = total_tuitions
        cb_data['faq_rules']['demo_rule'] = demo_rule

        save_chatbot_data(cb_data)

        # Update DB stats as well
        conn = database.get_db()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE academy_stats 
            SET total_tuitions = ?, head_name = ?, head_phone = ?, head_email = ? 
            WHERE id = 1
        ''', (total_tuitions, head_name, head_phone, head_email))
        conn.commit()
        conn.close()

        flash("Chatbot academy data updated successfully!", "success")
        return redirect(url_for('head_dashboard'))

    cb_data = get_chatbot_data()
    return render_template('edit_chatbot_data.html', cb_data=cb_data)

# --- Teacher Dashboard ---
@app.route('/teacher/dashboard')
@login_required(role='teacher')
def teacher_dashboard():
    user_id = session.get('user_id')
    conn = database.get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM teachers WHERE user_id = ?", (user_id,))
    teacher = cursor.fetchone()

    teacher_id = teacher['id'] if teacher else None
    demo_requests = []
    if teacher_id:
        cursor.execute('''
            SELECT * FROM demo_requests 
            WHERE teacher_id = ? 
            ORDER BY id DESC
        ''', (teacher_id,))
        demo_requests = cursor.fetchall()

    conn.close()
    return render_template('teacher_dashboard.html', teacher=teacher, demo_requests=demo_requests)

@app.route('/teacher/update-profile', methods=['POST'])
@login_required(role='teacher')
def update_teacher_profile():
    user_id = session.get('user_id')
    full_name = request.form.get('full_name')
    subject = request.form.get('subject')
    experience_years = int(request.form.get('experience_years', 0))
    speciality = request.form.get('speciality')
    fees_per_month = int(request.form.get('fees_per_month', 0))
    availability_hours = request.form.get('availability_hours')
    hours_per_day = float(request.form.get('hours_per_day', 1.0))
    mode = request.form.get('mode')
    syllabus = request.form.get('syllabus')
    preferred_area = request.form.get('preferred_area')
    phone = request.form.get('phone')

    conn = database.get_db()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE teachers SET 
            full_name = ?, subject = ?, experience_years = ?, speciality = ?,
            fees_per_month = ?, availability_hours = ?, hours_per_day = ?,
            mode = ?, syllabus = ?, preferred_area = ?, phone = ?
        WHERE user_id = ?
    ''', (
        full_name, subject, experience_years, speciality, fees_per_month,
        availability_hours, hours_per_day, mode, syllabus, preferred_area, phone, user_id
    ))
    cursor.execute("UPDATE users SET full_name = ?, phone = ? WHERE id = ?", (full_name, phone, user_id))
    conn.commit()
    conn.close()

    session['full_name'] = full_name
    flash("Teacher profile updated successfully!", "success")
    return redirect(url_for('teacher_dashboard'))

# --- Demo Request Actions (Teacher & Head) ---
@app.route('/demo-request/<int:req_id>/action', methods=['POST'])
def demo_request_action(req_id):
    if 'role' not in session or session['role'] not in ['teacher', 'head']:
        flash("Unauthorized action.", "danger")
        return redirect(url_for('login_select'))

    action = request.form.get('action') # 'accept', 'reject', 'confirm_tuition'
    conn = database.get_db()
    cursor = conn.cursor()

    if action == 'accept':
        cursor.execute("UPDATE demo_requests SET status = 'Accepted' WHERE id = ?", (req_id,))
        flash("Demo request accepted! Please call student to coordinate timing.", "success")
    elif action == 'reject':
        cursor.execute("UPDATE demo_requests SET status = 'Rejected' WHERE id = ?", (req_id,))
        flash("Demo request rejected.", "info")
    elif action == 'confirm_tuition':
        # "After demo, tuition is confirmed. Then total tuitions count increases by 1."
        cursor.execute("SELECT tuition_confirmed FROM demo_requests WHERE id = ?", (req_id,))
        req = cursor.fetchone()
        if req and not req['tuition_confirmed']:
            cursor.execute("UPDATE demo_requests SET status = 'Tuition Confirmed', tuition_confirmed = 1 WHERE id = ?", (req_id,))
            conn.commit()
            conn.close()
            new_count = database.increment_tuitions()
            flash(f"Tuition successfully confirmed! Total academy tuitions increased to {new_count}.", "success")
            if session['role'] == 'head':
                return redirect(url_for('head_dashboard'))
            return redirect(url_for('teacher_dashboard'))

    conn.commit()
    conn.close()

    if session['role'] == 'head':
        return redirect(url_for('head_dashboard'))
    return redirect(url_for('teacher_dashboard'))

# --- Student Dashboard ---
@app.route('/student/dashboard')
@login_required(role='student')
def student_dashboard():
    user_id = session.get('user_id')
    conn = database.get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students WHERE user_id = ?", (user_id,))
    student = cursor.fetchone()

    demo_requests = []
    if student:
        cursor.execute('''
            SELECT d.*, t.full_name as teacher_name, t.phone as teacher_phone
            FROM demo_requests d
            LEFT JOIN teachers t ON d.teacher_id = t.id
            WHERE d.student_id = ? OR d.student_phone = ?
            ORDER BY d.id DESC
        ''', (student['id'], student['phone_number']))
        demo_requests = cursor.fetchall()

    conn.close()
    return render_template('student_dashboard.html', student=student, demo_requests=demo_requests)

@app.route('/student/update-profile', methods=['POST'])
@login_required(role='student')
def update_student_profile():
    user_id = session.get('user_id')
    full_name = request.form.get('full_name')
    class_grade = request.form.get('class_grade')
    subject_needed = request.form.get('subject_needed')
    area_location = request.form.get('area_location')
    mode_needed = request.form.get('mode_needed')
    phone_number = request.form.get('phone_number')

    conn = database.get_db()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE students SET 
            full_name = ?, class_grade = ?, subject_needed = ?,
            area_location = ?, mode_needed = ?, phone_number = ?
        WHERE user_id = ?
    ''', (full_name, class_grade, subject_needed, area_location, mode_needed, phone_number, user_id))
    cursor.execute("UPDATE users SET full_name = ?, phone = ? WHERE id = ?", (full_name, phone_number, user_id))
    conn.commit()
    conn.close()

    session['full_name'] = full_name
    flash("Student profile updated successfully!", "success")
    return redirect(url_for('student_dashboard'))

# ==========================================
# 5. AI CHATBOT ENGINE (Rule/Data-Based from chatbot_data.json)
# ==========================================
@app.route('/api/chat', methods=['POST'])
def api_chat():
    data = request.get_json() or {}
    user_message = data.get('message', '').strip()
    if not user_message:
        return jsonify({"reply": "Hello! How can I help you today? Ask me about our 8 courses, teachers, fees, demo class rule, or head of academy."})

    q = user_message.lower()
    cb_data = get_chatbot_data()
    courses = cb_data.get('courses', [])
    head = cb_data.get('head_of_academy', {})
    demo_rule = cb_data.get('demo_rule', "First Demo Class is FREE, after demo tuition will be confirmed.")
    
    # Always fetch latest live count from DB if available, fallback to json
    stats = database.get_stats()
    total_tuitions = stats['total_tuitions'] if stats else cb_data.get('total_tuitions_given', 47)
    fallback_reply = cb_data.get('faq_rules', {}).get('out_of_scope_reply', "Sorry, please contact Head of Academy for this.")

    # 1. How many courses do we have? List all 8 courses
    if any(k in q for k in ["how many course", "how many courses", "list of courses", "list all courses", "what courses", "courses do we have", "all courses", "courses available", "available courses", "show courses", "8 courses"]):
        course_names = [f"• {c['id']}. <strong>{c['course_name']}</strong> (Teacher: {c['teacher_name']} | Fee: {c['fees_display']})" for c in courses]
        reply = (
            f"We offer <strong>{len(courses)} specialized courses</strong> at Bright Tutor Academy:<br><br>"
            + "<br>".join(course_names)
            + "<br><br>💡 <em>First Demo Class is FREE! Click 'Book Free Demo' on any course to get started.</em>"
        )
        return jsonify({"reply": reply})

    # 2. Demo class rule
    if any(k in q for k in ["demo rule", "demo class rule", "demo free", "free demo", "how demo works", "demo policy", "demo trial", "free trial", "first demo"]):
        reply = f"🎓 <strong>Demo Class Rule:</strong><br><br>{demo_rule}"
        return jsonify({"reply": reply})

    # 3. Who is the head of academy? / Contact head
    if any(k in q for k in ["head of academy", "who is the head", "who is head", "head name", "principal", "director", "founder", "head contact", "who runs"]):
        reply = (
            f"👤 <strong>Head of Academy:</strong><br><br>"
            f"<strong>{head.get('name', 'Sir Muhammad Rizwan')}</strong><br>"
            f"<em>{head.get('title', 'Head & Founder')}</em><br><br>"
            f"📞 <strong>Phone:</strong> {head.get('phone', '0312-9876543')}<br>"
            f"✉️ <strong>Email:</strong> {head.get('email', 'head@brighttutor.com')}<br>"
            f"📍 <strong>Office:</strong> {head.get('office_address', 'Main University Road, Gulshan-e-Iqbal, Karachi')}<br><br>"
            f"ℹ️ {head.get('about', '')}"
        )
        return jsonify({"reply": reply})

    # 4. How many tuitions have been given from this academy till now?
    if any(k in q for k in ["how many tuition", "how many tuitions", "total tuition", "total tuitions", "tuitions given", "tuitions have been given", "tuition count"]):
        reply = f"📊 <strong>Academy Track Record:</strong><br><br><strong>{total_tuitions} tuitions</strong> have been successfully given from Bright Tutor Academy till now!"
        return jsonify({"reply": reply})

    # 5. Teacher of each course / Who is teacher of [Course] / Details of teacher
    # Match specific courses first
    course_keywords = {
        "math": ["math", "mathematics", "calculus", "algebra", "tariq"],
        "physics": ["physics", "farhan", "mechanics"],
        "chemistry": ["chemistry", "ayesha", "organic"],
        "biology": ["biology", "bio", "zainab", "mcat", "mdcat"],
        "english": ["english", "salman", "ielts", "grammar"],
        "urdu / islamiat": ["urdu", "islamiat", "islamiyat", "hamza"],
        "computer science": ["computer science", "computer", "cs", "bilal", "programming", "python"],
        "quran / hifz": ["quran", "hifz", "tajweed", "usman", "nazra"]
    }

    matched_course = None
    for c in courses:
        c_name_lower = c['course_name'].lower()
        # check direct match
        if c_name_lower in q:
            matched_course = c
            break
        # check teacher name
        t_name_lower = c['teacher_name'].lower()
        if any(part in q for part in t_name_lower.split() if len(part) > 3):
            matched_course = c
            break
        # check keyword aliases
        for key, kws in course_keywords.items():
            if key in c_name_lower and any(kw in q for kw in kws):
                matched_course = c
                break
        if matched_course:
            break

    # If specific course is asked
    if matched_course:
        # If user asks about teacher, experience, availability, full profile:
        is_teacher_profile_query = any(w in q for w in ["who is", "who teaches", "teacher", "experience", "profile", "availability", "hours", "teach", "online or physical", "details"])
        
        if not is_teacher_profile_query:
            # Check if asked specifically for fees
            if any(w in q for w in ["fee", "fees", "cost", "charges", "price", "rate"]):
                reply = (
                    f"💰 <strong>{matched_course['course_name']} Fee:</strong><br><br>"
                    f"The tuition fee for <strong>{matched_course['course_name']}</strong> taught by "
                    f"<strong>{matched_course['teacher_name']}</strong> is <strong>{matched_course['fees_display']}</strong>.<br>"
                    f"<em>(Includes {matched_course['hours_per_day']} hours/day, {matched_course['mode']} mode)</em>"
                )
                return jsonify({"reply": reply})

            # Check if asked specifically for syllabus
            if any(w in q for w in ["syllabus", "board", "curriculum", "topics"]):
                reply = (
                    f"📖 <strong>{matched_course['course_name']} Syllabus & Board:</strong><br><br>"
                    f"<strong>Course:</strong> {matched_course['course_name']}<br>"
                    f"<strong>Teacher:</strong> {matched_course['teacher_name']}<br>"
                    f"<strong>Syllabus / Board Covered:</strong> {matched_course['syllabus']}<br>"
                    f"<strong>Speciality:</strong> {matched_course['speciality']}"
                )
                return jsonify({"reply": reply})

        # Otherwise give full teacher details as required by specification:
        # "Who is the teacher of each course? What is his experience, fees, availability hours, speciality, syllabus, how many hours he will teach, online or physical?"
        reply = (
            f"👨‍🏫 <strong>{matched_course['course_name']} Tutor Profile:</strong><br><br>"
            f"• <strong>Teacher:</strong> {matched_course['teacher_name']}<br>"
            f"• <strong>Experience:</strong> {matched_course['experience']}<br>"
            f"• <strong>Fees per Month:</strong> {matched_course['fees_display']}<br>"
            f"• <strong>Availability Hours:</strong> {matched_course['availability_hours']}<br>"
            f"• <strong>Teaching Hours:</strong> {matched_course['hours_per_day']} hours per day<br>"
            f"• <strong>Mode:</strong> {matched_course['mode']}<br>"
            f"• <strong>Speciality:</strong> {matched_course['speciality']}<br>"
            f"• <strong>Syllabus / Board:</strong> {matched_course['syllabus']}<br>"
            f"• <strong>Area:</strong> {matched_course.get('preferred_area', 'Karachi & Online')}<br><br>"
            f"💡 <em>Book a FREE demo class with {matched_course['teacher_name']} today!</em>"
        )
        return jsonify({"reply": reply})

    # 6. General fees of all courses
    if any(k in q for k in ["fees of each course", "what are the fees", "all fees", "fee structure", "course fees", "tuition fees", "fee list", "how much fee"]):
        fee_items = [f"• <strong>{c['course_name']}:</strong> {c['fees_display']} (Teacher: {c['teacher_name']})" for c in courses]
        reply = (
            "💰 <strong>Monthly Fees for All 8 Courses:</strong><br><br>"
            + "<br>".join(fee_items)
            + "<br><br>💡 <em>First Demo Class is FREE, after demo tuition will be confirmed.</em>"
        )
        return jsonify({"reply": reply})

    # 7. General syllabus of each course
    if any(k in q for k in ["syllabus of each course", "all syllabus", "syllabuses", "syllabus of all", "course syllabus", "boards covered"]):
        syl_items = [f"• <strong>{c['course_name']}</strong> ({c['teacher_name']}): {c['syllabus']}" for c in courses]
        reply = (
            "📖 <strong>Syllabus / Boards Covered for All 8 Courses:</strong><br><br>"
            + "<br><br>".join(syl_items)
        )
        return jsonify({"reply": reply})

    # 8. Who are the teachers of each course / List all teachers
    if any(k in q for k in ["teachers of each course", "who is the teacher of each", "all teachers", "list of teachers", "tutor list", "teachers list", "who are the teachers", "which course is best"]):
        t_items = []
        for c in courses:
            t_items.append(
                f"• <strong>{c['course_name']}</strong>: {c['teacher_name']} ({c['experience']} exp)<br>"
                f"  Fee: {c['fees_display']} | Hours: {c['availability_hours']} ({c['hours_per_day']} hr/day)<br>"
                f"  Mode: {c['mode']} | Syllabus: {c['syllabus']}<br>"
                f"  Speciality: {c['speciality']}"
            )
        reply = "👨‍🏫 <strong>Our 8 Expert Tutors:</strong><br><br>" + "<br><br>".join(t_items)
        return jsonify({"reply": reply})

    # 9. Greeting / General help
    if any(k in q.split() for k in ["hi", "hello", "hey", "assalam", "salam", "help"]):
        reply = (
            "Hello and welcome to <strong>Bright Tutor Academy</strong>! 🌟<br><br>"
            "I can answer questions regarding our academy data:<br>"
            "1. <strong>Courses:</strong> 'How many courses do we have?'<br>"
            "2. <strong>Teachers:</strong> 'Who is the teacher of Math?' (or any subject)<br>"
            "3. <strong>Fees:</strong> 'What are the fees of each course?'<br>"
            "4. <strong>Demo Rule:</strong> 'What is the demo class rule?'<br>"
            "5. <strong>Head:</strong> 'Who is the head of academy?'<br>"
            "6. <strong>Stats:</strong> 'How many tuitions have been given till now?'<br>"
            "7. <strong>Syllabus:</strong> 'What is the syllabus of Physics?'"
        )
        return jsonify({"reply": reply})

    # 10. Strict requirement:
    # "If user asks anything outside this data, chatbot must say: 'Sorry, please contact Head of Academy for this.'"
    reply = f"{fallback_reply}<br><br>Contact Head: <strong>{head.get('name', 'Sir Muhammad Rizwan')}</strong> (📞 {head.get('phone', '0312-9876543')}, ✉️ {head.get('email', 'head@brighttutor.com')})."
    return jsonify({"reply": reply})

if __name__ == '__main__':
    print("Starting Bright Tutor Academy on http://127.0.0.1:5000")
    app.run(debug=True, host='127.0.0.1', port=5000)
