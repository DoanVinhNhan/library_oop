import unittest
from app import create_app, db
from app.services.user_factory import UserFactory
from app.infrastructure.session_manager import SessionManager
from app.models.catalog import Biblio

class FrontendLogicTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app('testing')
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()
        
        # Setup Data
        self.admin = UserFactory.create_user('ADMIN', 'admin', 'a@lms.com', 'x')
        self.member = UserFactory.create_user('MEMBER', 'mem', 'm@lms.com', 'x')
        db.session.add_all([self.admin, self.member])
        db.session.commit()
        
        self.sm = SessionManager()
        self.admin_session = self.sm.create_session(self.admin.id)
        self.member_session = self.sm.create_session(self.member.id)

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_01_guest_access(self):
        """Guests should see Landing page, not Dashboard"""
        resp = self.client.get('/')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'Sign In', resp.data)
        self.assertNotIn(b'Quick Actions', resp.data) # Dashboard specific

    def test_02_member_dashboard(self):
        """Member sees Dashboard but restricted actions"""
        self.client.set_cookie('session_id', self.member_session)
        resp = self.client.get('/')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'Dashboard', resp.data)
        self.assertIn(b'mem', resp.data) # Username
        
        # Should NOT see Admin Link
        self.assertNotIn(b'Admin Panel', resp.data)
        
    def test_03_admin_dashboard(self):
        """Admin sees Dashboard and Admin actions"""
        self.client.set_cookie('session_id', self.admin_session)
        resp = self.client.get('/')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'Admin Panel', resp.data)

    def test_04_admin_page_access(self):
        """Role-Based Access Control for Admin Page"""
        # Member -> 403
        self.client.set_cookie('session_id', self.member_session)
        resp = self.client.get('/ui/admin')
        self.assertEqual(resp.status_code, 403)
        self.assertIn(b'Unauthorized Access', resp.data)

        # Admin -> 200
        self.client.set_cookie('session_id', self.admin_session)
        resp = self.client.get('/ui/admin')
        self.assertEqual(resp.status_code, 200)

    def test_05_circulation_page_access(self):
        """Role-Based Access Control for Circulation"""
        # Member -> 403
        self.client.set_cookie('session_id', self.member_session)
        resp = self.client.get('/ui/circulation')
        self.assertEqual(resp.status_code, 403)

        # Admin -> 200
        self.client.set_cookie('session_id', self.admin_session)
        resp = self.client.get('/ui/circulation')
        self.assertEqual(resp.status_code, 200)

if __name__ == '__main__':
    unittest.main()
