import unittest, time
from app import app

class TestMore(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        self.client = app.test_client()
        self.u = 'u' + str(int(time.time()))

    def head(self):
        self.client.post('/login/head', data={'username':'admin','password':'Bright@Head2026'})

    def test_head_dashboard(self):
        self.head()
        r = self.client.get('/head/dashboard')
        self.assertEqual(r.status_code, 200)

    def test_head_edit_chatbot(self):
        self.head()
        r = self.client.get('/head/edit-chatbot-data')
        self.assertIn(r.status_code, [200, 302])

    def test_chatbot_many(self):
        for q in ['hello','who are the teachers','which course is best','fees','timing','contact','how many tuitions','math','physics','demo','location','xyzabc']:
            r = self.client.post('/api/chat', json={'message': q})
            self.assertEqual(r.status_code, 200)

    def test_search_many(self):
        for q in ['Math','Physics','','Sir','Chemistry']:
            r = self.client.get('/search?q=' + q)
            self.assertIn(r.status_code, [200, 302])

    def test_register_and_login_teacher(self):
        r = self.client.post('/register/teacher', data={
            'full_name':'Cov Teacher','subject':'Math','username':self.u,
            'password':'test123','phone':'03001234567','email':'c@test.com',
            'experience_years':'3','fees_per_month':'5000','availability_hours':'5 to 9',
            'hours_per_day':'2','mode':'Online','syllabus':'Karachi','speciality':'Math',
            'preferred_area':'Gulshan'}, follow_redirects=True)
        self.assertEqual(r.status_code, 200)
        r = self.client.post('/login/teacher', data={'username':self.u,'password':'test123'}, follow_redirects=True)
        self.assertEqual(r.status_code, 200)
        r = self.client.get('/teacher/dashboard')
        self.assertIn(r.status_code, [200, 302])

    def test_register_and_login_student(self):
        r = self.client.post('/register/student', data={
            'full_name':'Cov Student','class_grade':'10','subject_needed':'Math',
            'area_location':'Gulshan','mode_needed':'Online','phone_number':'03001234567',
            'username':self.u+'s','password':'test123','email':'s@test.com'}, follow_redirects=True)
        self.assertEqual(r.status_code, 200)
        r = self.client.post('/login/student', data={'username':self.u+'s','password':'test123'}, follow_redirects=True)
        self.assertEqual(r.status_code, 200)
        r = self.client.get('/student/dashboard')
        self.assertIn(r.status_code, [200, 302])

    def test_book_demo_post(self):
        r = self.client.post('/book-demo', data={
            'student_name':'Cov Student','student_phone':'03001234567','student_class':'10',
            'subject':'Math','area':'Gulshan','mode':'Online','preferred_time':'5 PM',
            'teacher_id':'1'}, follow_redirects=True)
        self.assertIn(r.status_code, [200, 302])

    def test_wrong_logins(self):
        for url in ['/login/teacher','/login/student','/login/head']:
            r = self.client.post(url, data={'username':'nope','password':'nope'}, follow_redirects=True)
            self.assertEqual(r.status_code, 200)

    def test_demo_success(self):
        r = self.client.get('/demo-success')
        self.assertIn(r.status_code, [200, 302])

if __name__ == '__main__':
    unittest.main()
