import unittest, time
from app import app

class TestMore2(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        self.client = app.test_client()
        self.u = 'v' + str(int(time.time()))

    def head(self):
        self.client.post('/login/head', data={'username':'admin','password':'Bright@Head2026'})

    def test_head_actions(self):
        self.head()
        r = self.client.post('/head/verify-teacher/1', follow_redirects=True)
        self.assertIn(r.status_code, [200, 302])
        r = self.client.post('/head/update-fees/1', data={'fees':'7000','default_fees':'7000','new_fees':'7000'}, follow_redirects=True)
        self.assertIn(r.status_code, [200, 302])
        r = self.client.post('/head/add-teacher', data={
            'full_name':'Head Added','subject':'English','username':self.u,
            'password':'test123','phone':'03001234567','email':'h@test.com',
            'experience_years':'4','fees_per_month':'6000','availability_hours':'4 to 8',
            'hours_per_day':'2','mode':'Online','syllabus':'Karachi','speciality':'English',
            'preferred_area':'Gulshan'}, follow_redirects=True)
        self.assertIn(r.status_code, [200, 302])

    def test_teacher_update(self):
        self.client.post('/register/teacher', data={
            'full_name':'Upd Teacher','subject':'Physics','username':self.u+'t',
            'password':'test123','phone':'03001234567','email':'t@test.com',
            'experience_years':'3','fees_per_month':'5000','availability_hours':'5 to 9',
            'hours_per_day':'2','mode':'Online','syllabus':'Karachi','speciality':'Physics',
            'preferred_area':'Gulshan'})
        self.client.post('/login/teacher', data={'username':self.u+'t','password':'test123'})
        r = self.client.get('/teacher/dashboard')
        self.assertIn(r.status_code, [200, 302])
        r = self.client.post('/teacher/update-profile', data={
            'full_name':'Upd Teacher','subject':'Physics','phone':'03009998887',
            'email':'t2@test.com','experience_years':'5','fees_per_month':'6500',
            'availability_hours':'6 to 10','hours_per_day':'3','mode':'Online',
            'syllabus':'Federal','speciality':'Physics','preferred_area':'Johar'}, follow_redirects=True)
        self.assertIn(r.status_code, [200, 302])

    def test_student_update(self):
        self.client.post('/register/student', data={
            'full_name':'Upd Student','class_grade':'9','subject_needed':'Math',
            'area_location':'Gulshan','mode_needed':'Online','phone_number':'03001234567',
            'username':self.u+'s','password':'test123','email':'s@test.com'})
        self.client.post('/login/student', data={'username':self.u+'s','password':'test123'})
        r = self.client.get('/student/dashboard')
        self.assertIn(r.status_code, [200, 302])
        r = self.client.post('/student/update-profile', data={
            'full_name':'Upd Student','class_grade':'10','subject_needed':'Physics',
            'area_location':'Johar','mode_needed':'Physical','phone_number':'03009998887',
            'email':'s2@test.com'}, follow_redirects=True)
        self.assertIn(r.status_code, [200, 302])

    def test_demo_action(self):
        self.head()
        for a in ['confirm','reject','Confirmed','Rejected','accept','delete']:
            r = self.client.post('/demo-request/1/action', data={'action':a,'status':a}, follow_redirects=True)
            self.assertIn(r.status_code, [200, 302])

    def test_chatbot_more(self):
        for q in ['assalamualaikum','hi','best teacher','urdu','chemistry fees','biology','computer','quran','english','online','physical','address','phone number','email','head','sir rizwan','book demo','free demo','class 10','matric','inter','o level','a level','']:
            r = self.client.post('/api/chat', json={'message': q})
            self.assertEqual(r.status_code, 200)

if __name__ == '__main__':
    unittest.main()
