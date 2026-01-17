import unittest
from io import BytesIO
from app import create_app, db
from app.services.import_factory import ImportFactory, CSVImportStrategy
from app.services.catalog_service import CatalogService

class TestImportFactory(unittest.TestCase):
    def setUp(self):
        self.app = create_app('testing')
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()
        self.catalog_service = CatalogService()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_factory_strategy_selection(self):
        factory = ImportFactory(self.catalog_service)
        
        csv_strategy = factory.get_strategy("books.csv")
        self.assertIsInstance(csv_strategy, CSVImportStrategy)
        
        invalid_strategy = factory.get_strategy("books.pdf")
        self.assertIsNone(invalid_strategy)

    def test_csv_import(self):
        csv_content = b"Title,Author,ISBN,Publisher,CopiesCount\nTest Book,Test Author,1234567890,Test Pub,2"
        count, errors = self.catalog_service.bulk_import(csv_content, "test.csv")
        
        self.assertEqual(count, 1)
        self.assertEqual(len(errors), 0)
        
        # Verify DB
        from app.models.catalog import Biblio, BookItem
        biblio = Biblio.query.filter_by(isbn="1234567890").first()
        self.assertIsNotNone(biblio)
        self.assertEqual(biblio.title, "Test Book")
        
        items_count = BookItem.query.filter_by(biblio_id=biblio.id).count()
        self.assertEqual(items_count, 2)

if __name__ == '__main__':
    unittest.main()
