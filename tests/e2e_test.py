import unittest
from datetime import datetime, timedelta
from app import create_app, db
from app.services.user_factory import UserFactory
from app.services.catalog_service import CatalogService
from app.infrastructure.lending_facade import LendingFacade
from app.services.return_service import ReturnService

class EndToEndTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app('testing')
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()

        self.catalog = CatalogService()
        self.facade = LendingFacade()
        self.return_svc = ReturnService()
        self.dao = UserFactory()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_full_library_flow(self):
        """
        Simulate a full lifecycle:
        1. create Admin/Librarian/Member
        2. Librarian adds Book
        3. Member searches Book
        4. LendingFacade checks out Book
        5. Wait/Simulate Overdue
        6. ReturnService processes Return & Fine
        """
        # 1. Actors
        admin = UserFactory.create_user('ADMIN', username='adm', email='a@l.com', password_hash='x')
        lib = UserFactory.create_user('LIBRARIAN', username='lib', email='l@l.com', password_hash='x')
        mem = UserFactory.create_user('MEMBER', username='mem', email='m@l.com', password_hash='x')
        db.session.add_all([admin, lib, mem])
        db.session.commit()

        # 2. Add Book
        # (Assuming Auth permissions checked in Controller, verifying Service logic here)
        biblio = self.catalog.add_biblio({'title': 'Design Patterns', 'author': 'GoF'})
        item, _ = self.catalog.add_book_item(biblio.id, 'DP-101')
        db.session.commit()

        # 3. Search
        results = self.catalog.search_books('Design', 'TITLE')
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]['available_copies'], 1)

        # 4. Checkout
        loan, err = self.facade.checkout_book(mem.id, 'DP-101')
        self.assertIsNone(err)
        self.assertIsNotNone(loan)

        # 5. Simulate Overdue
        loan.due_date = datetime.utcnow() - timedelta(days=1)
        db.session.commit()

        # 6. Return
        res, err = self.return_svc.process_return('DP-101')
        self.assertIsNone(err)
        self.assertGreater(res['fine'], 0)

        print("\n=== E2E Test Completed Successfully ===")

if __name__ == '__main__':
    unittest.main()
