import unittest
import os
from app import create_app, db
from app.infrastructure.configuration_manager import ConfigurationManager
from app.infrastructure.session_manager import SessionManager
from app.infrastructure.audit_log_service import AuditLogService

class Phase1TestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app('testing')
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_configuration_singleton(self):
        """Test that ConfigurationManager is a Singleton."""
        cm1 = ConfigurationManager()
        cm2 = ConfigurationManager()
        self.assertIs(cm1, cm2)
        
        cm1.load_config('testing')
        self.assertTrue(cm1.get_setting('TESTING'))

    def test_session_manager_singleton(self):
        """Test that SessionManager is a Singleton."""
        sm1 = SessionManager()
        sm2 = SessionManager()
        self.assertIs(sm1, sm2)
        
        session_id = sm1.create_session('user1', 'admin')
        self.assertTrue(sm2.is_active(session_id))

    def test_audit_log(self):
        """Test AuditLogService instantiation."""
        service = AuditLogService(log_file='test_audit.log')
        service.log_action('TEST', 'system', 'Phase 1 check')
        self.assertTrue(os.path.exists('test_audit.log'))
        # Clean up
        if os.path.exists('test_audit.log'):
            os.remove('test_audit.log')

    def test_app_initialization(self):
        """Test that the app initializes and DB works."""
        self.assertIsNotNone(self.app)
        self.assertTrue(str(db.engine.url).startswith('sqlite'))

if __name__ == '__main__':
    unittest.main()
