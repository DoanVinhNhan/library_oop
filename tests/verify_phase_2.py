import unittest
import json
from app import create_app, db
from app.services.user_factory import UserFactory
from app.models.user import Member, Librarian

class Phase2TestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app('testing')
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_user_factory(self):
        """Test Factory Pattern for creating Users."""
        m = UserFactory.create_user('MEMBER', username='mem1', email='m1@test.com', password_hash='x', role='MEMBER')
        l = UserFactory.create_user('LIBRARIAN', username='lib1', email='l1@test.com', password_hash='x', role='LIBRARIAN')
        
        self.assertIsInstance(m, Member)
        self.assertIsInstance(l, Librarian)
        self.assertEqual(m.role, 'MEMBER')

    def test_register_member_api(self):
        """Test Registration API."""
        resp = self.client.post('/member/register', json={
            'username': 'newuser',
            'password': 'password123',
            'email': 'new@test.com'
        })
        self.assertEqual(resp.status_code, 201)
        
        # Duplicate check
        resp2 = self.client.post('/member/register', json={
            'username': 'newuser',
            'password': 'password123',
            'email': 'other@test.com'
        })
        self.assertEqual(resp2.status_code, 400)

    def test_login_flow(self):
        """Test Login Flow."""
        # 1. Setup Admin
        self.client.post('/auth/setup')
        
        # 2. Login
        resp = self.client.post('/auth/login', json={
            'username': 'admin',
            'password': 'admin123'
        })
        self.assertEqual(resp.status_code, 200)
        data = json.loads(resp.data)
        self.assertIn('session_id', data)

    def test_failed_login(self):
        resp = self.client.post('/auth/login', json={
            'username': 'nonexistent',
            'password': 'wrong'
        })
        self.assertEqual(resp.status_code, 401)

if __name__ == '__main__':
    unittest.main()
