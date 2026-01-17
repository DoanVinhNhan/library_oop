import unittest
from datetime import datetime, timedelta
from app import create_app, db
from app.services.user_factory import UserFactory
from app.services.catalog_service import CatalogService
from app.infrastructure.lending_facade import LendingFacade
from app.services.return_service import ReturnService
from app.models.catalog import ItemState
from app.models.circulation import LoanStatus

class Phase4TestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app('testing')
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()
        
        # Setup Data
        self.member = UserFactory.create_user('MEMBER', username='borower', email='b@test.com', password_hash='x')
        db.session.add(self.member)
        
        self.catalog = CatalogService()
        self.biblio = self.catalog.add_biblio({'title': 'Test Book', 'author': 'Tester'})
        self.item, _ = self.catalog.add_book_item(self.biblio.id, 'TEST-100')
        db.session.commit()

        self.facade = LendingFacade()
        self.return_svc = ReturnService()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_checkout_scenario(self):
        # 1. Success Checkout
        loan, err = self.facade.checkout_book(self.member.id, 'TEST-100')
        self.assertIsNotNone(loan)
        self.assertIsNone(err)
        self.assertEqual(loan.status, LoanStatus.ACTIVE)
        
        # Verify Item State
        db.session.refresh(self.item)
        self.assertEqual(self.item.status, ItemState.LOANED)

    def test_return_with_fine(self):
        # 1. Checkout
        loan, _ = self.facade.checkout_book(self.member.id, 'TEST-100')
        
        # 2. Simulate Overdue (Due date was 5 days ago)
        loan.due_date = datetime.utcnow() - timedelta(days=5)
        db.session.commit()
        
        # 3. Return
        res, err = self.return_svc.process_return('TEST-100')
        self.assertIsNone(err)
        self.assertGreater(res['fine'], 0) # Should have fine
        
        # Verify
        db.session.refresh(loan)
        self.assertEqual(loan.status, LoanStatus.RETURNED)
        db.session.refresh(self.item)
        self.assertEqual(self.item.status, ItemState.AVAILABLE)

if __name__ == '__main__':
    unittest.main()
