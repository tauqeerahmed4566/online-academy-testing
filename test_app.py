import unittest
from app import app

class TestBrightTutor(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        self.client = app.test_client()

    def test_home_page(self):
        r = self.client.get('/')
        self.assertEqual(r.status_code, 200)

    def test_courses_page(self):
        r = self.client.get('/courses')
        self.assertEqual(r.status_code, 200)

    def test_search_page(self):
        r = self.client.get('/search?q=Math')
        self.assertIn(r.status_code, [200, 302])

    def test_book_demo_page(self):
        r = self.client.get('/book-demo')
        self.assertEqual(r.status_code, 200)

    def test_login_page(self):
        r = self.client.get('/login')
        self.assertEqual(r.status_code, 200)

    def test_head_login_page_no_password_shown(self):
        r = self.client.get('/login/head')
        self.assertEqual(r.status_code, 200)
        self.assertNotIn(b'admin123', r.data)
        self.assertNotIn(b'Bright@Head2026', r.data)

    def test_head_login_wrong_password(self):
        r = self.client.post('/login/head', data={'username': 'admin', 'password': 'wrong'}, follow_redirects=True)
        self.assertNotIn(b'Bright@Head2026', r.data)

    def test_head_login_correct(self):
        r = self.client.post('/login/head', data={'username': 'admin', 'password': 'Bright@Head2026'}, follow_redirects=True)
        self.assertEqual(r.status_code, 200)

    def test_teacher_login_page(self):
        r = self.client.get('/login/teacher')
        self.assertEqual(r.status_code, 200)

    def test_student_login_page(self):
        r = self.client.get('/login/student')
        self.assertEqual(r.status_code, 200)

    def test_register_teacher_page(self):
        r = self.client.get('/register/teacher')
        self.assertEqual(r.status_code, 200)

    def test_register_student_page(self):
        r = self.client.get('/register/student')
        self.assertEqual(r.status_code, 200)

    def test_teacher_register_bad_phone(self):
        r = self.client.post('/register/teacher', data={
            'full_name': 'Test Teacher', 'subject': 'Math',
            'username': 'badphoneuser', 'password': 'test123',
            'phone': 'abcdefg', 'email': 'a@test.com',
            'experience_years': '5', 'fees_per_month': '5000',
            'availability_hours': '5 to 9', 'hours_per_day': '2',
            'mode': 'Online', 'syllabus': 'Karachi', 'speciality': 'Math',
            'preferred_area': 'Gulshan'
        }, follow_redirects=True)
        self.assertIn(b'only digits', r.data)

    def test_chatbot_which_course_is_best(self):
        r = self.client.post('/api/chat', json={'message': 'which course is best'})
        self.assertEqual(r.status_code, 200)

    def test_logout(self):
        r = self.client.get('/logout', follow_redirects=True)
        self.assertEqual(r.status_code, 200)

if __name__ == '__main__':
    unittest.main()
