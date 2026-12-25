import sqlite3
import json

db_path = r"C:\Users\user\.gemini\antigravity\scratch\bright_tutor_academy\bright_tutor.db"
json_path = r"C:\Users\user\.gemini\antigravity\scratch\bright_tutor_academy\chatbot_data.json"

conn = sqlite3.connect(db_path)
c = conn.cursor()
c.execute("UPDATE academy_stats SET total_tuitions = 47 WHERE id = 1")
c.execute("DELETE FROM users WHERE username IN ('test_teacher_iqbal', 'test_student_zayan')")
c.execute("DELETE FROM teachers WHERE full_name = 'Sir Iqbal Shah'")
c.execute("DELETE FROM students WHERE full_name = 'Zayan Tariq'")
c.execute("DELETE FROM demo_requests WHERE student_name = 'Zayan Tariq'")
conn.commit()
conn.close()

with open(json_path, 'r', encoding='utf-8') as f:
    d = json.load(f)
d['total_tuitions_given'] = 47
with open(json_path, 'w', encoding='utf-8') as f:
    json.dump(d, f, indent=2)

print("Database and chatbot_data.json successfully reset to 47 tuitions!")
