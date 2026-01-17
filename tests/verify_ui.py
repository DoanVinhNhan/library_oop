import unittest
from app import create_app

class UITestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app('testing')
        self.client = self.app.test_client()

    def test_ui_routes(self):
        # 1. Base URL
        resp = self.client.get('/')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'Welcome to the Library', resp.data)

        # 2. Catalog UI
        resp = self.client.get('/ui/catalog')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'Catalog Search', resp.data)
        
        # 3. Circulation UI
        resp = self.client.get('/ui/circulation')
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b'Circulation Desk', resp.data)

    def test_static_assets(self):
        resp = self.client.get('/static/css/style.css')
        self.assertEqual(resp.status_code, 200)
        
        resp = self.client.get('/static/js/main.js')
        self.assertEqual(resp.status_code, 200)

if __name__ == '__main__':
    unittest.main()
