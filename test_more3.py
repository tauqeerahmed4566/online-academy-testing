import unittest, time
from app import app

class TestMore3(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        self.client = app.test_client()
        self.u = 'w' + str(int(time.time()))

    def head(self):
        self.client.post('/login/head', data={'username':'admin','password':'Bright@Head2026'})

    def test_empty_and_duplicate(self):
        r = self.client.post('/register/teacher', data={}, follow_redirects=True)
        self.assertEqual(r.status_code, 200)
        r = self.client.post('/register/student', data={}, follow_redirects=True)
        self.assertEqual(r.status_code, 200)
        data = {'full_name':'Dup','subject':'Math','username':'admin','password':'x12345',
                'phone':'03001234567','email':'d@test.com','experience_years':'1',
                'fees_per_month':'1000','availability_hours':'5 to 9','hours_per_day':'1',
                'mode':'Online','syllabus':'K','speciality':'M','preferred_area':'G'}
        r = self.client.post('/register/teacher', data=data, follow_redirects=True)
        self.assertEqual(r.status_code, 200)
        sdata = {'full_name':'Dup','class_grade':'10','subject_needed':'Math',
                 'area_location':'G','mode_needed':'Online','phone_number':'03001234567',
                 'username':'admin','password':'x12345','email':'d@test.com'}
        r = self.client.post('/register/student', data=sdata, follow_redirects=True)
        self.assertEqual(r.status_code, 200)

    def test_edit_chatbot_post(self):
        self.head()
        r = self.client.get('/head/edit-chatbot-data')
        self.assertIn(r.status_code, [200, 302])
        r = self.client.post('/head/edit-chatbot-data', data={
            'head_name':'Sir Muhammad Rizwan','head_phone':'0312-9876543',
            'head_email':'head@brighttutor.com','total_tuitions':'49',
            'academy_name':'Bright Tutor Academy','address':'Karachi',
            'phone':'0312-9876543','email':'head@brighttutor.com'}, follow_redirects=True)
        self.assertIn(r.status_code, [200, 302])

    def test_book_demo_variants(self):
        for d in [{}, {'student_name':'A','student_phone':'03001234567','subject':'Math'},
                  {'student_name':'B','student_phone':'03001234567','student_class':'9','subject':'Physics','teacher_id':'2','area':'Johar','mode':'Physical','preferred_time':'6 PM','notes':'test'}]:
            r = self.client.post('/book-demo', data=d, follow_redirects=True)
            self.assertIn(r.status_code, [200, 302])
            r = self.client.post('/book_demo', data=d, follow_redirects=True)
            self.assertIn(r.status_code, [200, 302])

    def test_demo_action_teacher(self):
        self.client.post('/register/teacher', data={
            'full_name':'Demo T','subject':'Math','username':self.u,
            'password':'test123','phone':'03001234567','email':'dt@test.com',
            'experience_years':'3','fees_per_month':'5000','availability_hours':'5 to 9',
            'hours_per_day':'2','mode':'Online','syllabus':'K','speciality':'M','preferred_area':'G'})
        self.client.post('/login/teacher', data={'username':self.u,'password':'test123'})
        for a in ['confirm','reject','complete','Confirmed']:
            r = self.client.post('/demo-request/1/action', data={'action':a}, follow_redirects=True)
            self.assertIn(r.status_code, [200, 302])

    def test_chatbot_all(self):
        qs = ['what courses do you offer','course list','subjects','teachers list','who is head',
              'academy timing','opening hours','where are you located','address','contact number',
              'how to register','admission','enroll','join','tuition fees','monthly fees','charges',
              'discount','free trial','demo class','online classes','home tuition','female teacher',
              'male teacher','class 1','class 5','class 12','mdcat','ecat','ielts','spoken english',
              'hifz','nazra','tajweed','programming','python','thanks','thank you','bye','ok']
        for q in qs:
            r = self.client.post('/api/chat', json={'message': q})
            self.assertEqual(r.status_code, 200)

    def test_no_login_dashboards(self):
        for url in ['/head/dashboard','/teacher/dashboard','/student/dashboard','/head/edit-chatbot-data']:
            r = self.client.get(url, follow_redirects=True)
            self.assertEqual(r.status_code, 200)

if __name__ == '__main__':
    unittest.main()
