import unittest
import json
from app import create_app, db
from app.services.catalog_service import CatalogService
from app.models.catalog import ItemState

class Phase3TestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app('testing')
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()
        self.service = CatalogService()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_add_and_search_book(self):
        # 1. Add Biblio
        resp = self.client.post('/catalog/biblio', json={
            'title': 'The Great Gatsby',
            'author': 'F. Scott Fitzgerald',
            'isbn': '1234567890'
        })
        self.assertEqual(resp.status_code, 201)
        biblio_id = json.loads(resp.data)['id']

        # 2. Add Item
        resp2 = self.client.post('/catalog/item', json={
            'biblio_id': biblio_id,
            'barcode': 'GG-001'
        })
        self.assertEqual(resp2.status_code, 201)

        # 3. Search Title
        resp3 = self.client.get('/catalog/search?q=Gatsby&by=TITLE')
        data = json.loads(resp3.data)
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]['title'], 'The Great Gatsby')
        self.assertEqual(data[0]['available_copies'], 1)

    def test_strategy_switching(self):
        self.service.add_biblio({'title': 'Clean Code', 'author': 'Robert Martin'})
        
        # Search by Author
        resp = self.client.get('/catalog/search?q=Martin&by=AUTHOR')
        data = json.loads(resp.data)
        self.assertEqual(len(data), 1)

        # Search by Title (should find nothing for 'Martin')
        resp2 = self.client.get('/catalog/search?q=Martin&by=TITLE')
        data2 = json.loads(resp2.data)
        self.assertEqual(len(data2), 0)

if __name__ == '__main__':
    unittest.main()
