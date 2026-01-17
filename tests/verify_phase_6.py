import unittest
from app import create_app, db
from app.services.user_factory import UserFactory
from app.services.fine_service import FineService

class Phase6TestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app('testing')
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()
        
        self.member = UserFactory.create_user('MEMBER', username='debtor', email='d@t.com', password_hash='x')
        self.member.total_fines = 50.0
        db.session.add(self.member)
        db.session.commit()
        
        self.fine_svc = FineService()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_payment(self):
        # Pay partial
        self.fine_svc.pay_fine(self.member.id, 20.0)
        
        db.session.refresh(self.member)
        self.assertEqual(self.member.total_fines, 30.0)

    def test_sync_parser(self):
        from app.infrastructure.offline_sync import LogParser
        parser = LogParser()
        data = parser.parse_line("CHECKOUT 2023-01-01 BOOK-1 MEM-1")
        self.assertEqual(data['command'], 'CHECKOUT')
        self.assertEqual(data['barcode'], 'BOOK-1')

if __name__ == '__main__':
    unittest.main()
