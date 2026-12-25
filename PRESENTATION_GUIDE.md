# 🎓 Bright Tutor Academy - Class Presentation Guide & Demo Script

Welcome to your complete presentation guide for **Bright Tutor Academy**. Use this document during your class presentation to showcase the project smoothly and confidently.

---

## ⚡ 1-Click Launch Instructions

1. Go to your **Desktop**.
2. Open the **`Bright_Tutor_Academy`** folder.
3. Double-click **`Run_Bright_Tutor_Academy.bat`**.
4. Your browser will automatically open **`http://127.0.0.1:5000`**.

---

## 🕒 5-Minute Class Presentation Flow

### Step 1: Introduction (30 seconds)
> *"Respected teacher and classmates, today I am presenting **Bright Tutor Academy**, a complete full-stack web application designed to connect students with verified home and online tutors across Karachi and Pakistan. It is built using Python Flask, HTML5, CSS3, JavaScript, and an SQLite database, without using any paid third-party APIs."*

---

### Step 2: Homepage & 8 Core Courses (1 minute)
- **Show the Hero Banner & Stats:** Point out the 8 courses, verified tutors, and total tuitions given (47).
- **Show the Search Bar:** Filter tutors by:
  - Subject (e.g. *Math* or *Physics*)
  - Area (e.g. *Gulshan*, *DHA*, *Online*)
  - Max Fee (e.g. *7000*)
  - Mode (*Online*, *Physical*, or *Both*)
- **Show the 8 Course Cards:**
  1. **Math** (Sir Tariq Mehmood - 10 yrs exp, Cambridge & Karachi Board, PKR 7,000/mo)
  2. **Physics** (Engr. Farhan Siddiqui - 8 yrs exp, Federal & Karachi Board, PKR 6,500/mo)
  3. **Chemistry** (Dr. Ayesha Khan - 7 yrs exp, Cambridge & Sindh Board, PKR 6,000/mo)
  4. **Biology** (Dr. Zainab Bilal - 9 yrs exp, MCAT & Karachi Board, PKR 6,500/mo)
  5. **English** (Sir Salman Rashid - 11 yrs exp, Cambridge & IELTS, PKR 5,500/mo)
  6. **Urdu / Islamiat** (Ustadh Qari Hamza - 12 yrs exp, Urdu Adab, PKR 4,500/mo)
  7. **Computer Science** (Sir Bilal Ahmed - 6 yrs exp, Python & Web, PKR 8,000/mo)
  8. **Quran / Hifz** (Qari Muhammad Usman - 14 yrs exp, Tajweed & Hifz, PKR 4,000/mo)
- **Point out the Free Demo Guarantee Banner:**
  > *"First Demo Class is FREE, after demo tuition will be confirmed."*

---

### Step 3: Demonstrate the AI Academy Chatbot (1.5 minutes) ⭐ HIGHLIGHT
Click on the **"Ask Academy Bot"** button at the bottom-right on any page.

Explain:
> *"This chatbot is not a generic external AI. It operates strictly from our academy knowledge base stored in `chatbot_data.json`. It provides instant, accurate answers about our faculty, fees, demo policies, and track record."*

**Show these exact questions by clicking the pills or typing:**
1. **Pill "8 Courses"**:
   - Shows all 8 courses, assigned teachers, and fees.
2. **Pill "Demo Rule"**:
   - Answers: *"First Demo Class is FREE, after demo tuition will be confirmed."*
3. **Pill "Head of Academy"**:
   - Displays Sir Muhammad Rizwan's profile, phone number (`0312-9876543`), email, and office address.
4. **Pill "Math Teacher"**:
   - Returns full profile: Experience (10 years), Fees (PKR 7,000), Timings (4:00 PM to 8:00 PM, 2 hrs/day), Mode (Both), Speciality (Calculus & O/A Levels), and Syllabus (Cambridge & Karachi Board).
5. **Pill "Total Tuitions"**:
   - Shows: *"47 tuitions have been successfully given from Bright Tutor Academy till now!"*
6. **Out-of-Scope Test** (Type *"What is the capital of France?"* or *"Who won the match?"*):
   - Strict fallback triggers: *"Sorry, please contact Head of Academy for this."*

---

### Step 4: Booking Flow & Live Tuition Count Increment (1.5 minutes)
1. On the home page, click **"Book Free Demo"** on Math or Physics.
2. Fill student name (*e.g. Ali Ahmed*) and phone (*0300-1122334*).
3. Click **Submit** & show the success confirmation screen.
4. Open a new tab or click **Login** -> **Head / Admin Login**:
   - **Username:** `admin` | **Password:** `admin123`
5. Show the **Head Dashboard**:
   - Point out the new pending demo request for *Ali Ahmed*.
   - Click **"Accept"**.
   - After the demo, click **"Confirm Tuition (+1)"**.
6. **Show the Magic:**
   - The **Total Tuitions Given** counter immediately increases from **47 to 48** on the dashboard.
   - Open the Chatbot and ask *"How many tuitions have been given?"*
   - Chatbot now answers **48 tuitions**! Both the SQLite database and `chatbot_data.json` are synchronized!

---

### Step 5: The 3 Separate User Portals (30 seconds)
Show that there are 3 completely separate portals:
- **Head Portal (`/login/head`):** Verify teachers, add new teachers, set fees, track stats, edit chatbot knowledge base.
- **Teacher Portal (`/login/teacher`):** Tutors input their own experience, fees, hours, mode, syllabus, and manage assigned demo requests.
- **Student Portal (`/login/student`):** Students manage learning profile, class, preferred mode, and track demo statuses.

---

## 🔑 Login Accounts Cheat Sheet

| Role | Username | Password | Notes |
|---|---|---|---|
| **Head / Admin** | `admin` | `admin123` | Full academy director access |
| **Math Teacher** | `tariqmehmood` | `teacher123` | Sir Tariq Mehmood (Math) |
| **Physics Teacher** | `farhansiddiqui` | `teacher123` | Engr. Farhan Siddiqui (Physics) |
| **Chemistry Teacher**| `ayeshakhan` | `teacher123` | Dr. Ayesha Khan (Chemistry) |
| **New Teacher** | Click "Register as Teacher" | Custom | Uses full 9-field input form |
| **New Student** | Click "Register as Student" | Custom | Uses full 6-field input form |

---

## 💡 Anticipated Questions from Teachers & Evaluators

**Q: Where is the data stored?**  
*A: Persistent data is stored in SQLite (`bright_tutor.db`) with tables for users, teachers, students, courses, demo requests, and academy stats. Chatbot data is also mirrored in `chatbot_data.json` so the Head can inspect or modify it directly.*

**Q: How does the Chatbot work without OpenAI or paid APIs?**  
*A: It uses an intelligent rule and keyword extraction engine in Python (`/api/chat`). It parses user intent (course, teacher, fees, syllabus, demo rule, head details, total count) and queries `chatbot_data.json` dynamically. Any unmatched or general query strictly returns the required out-of-scope fallback message.*

**Q: Is it responsive for mobile phones?**  
*A: Yes, the CSS uses responsive grid layouts, clean blue-white variables, and mobile media queries.*
