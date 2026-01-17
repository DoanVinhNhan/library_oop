import unittest
from app import create_app, db
from app.services.export_factory import ExportFactory, CSVExporter

class Phase7TestCase(unittest.TestCase):
    def test_export_factory(self):
        exp = ExportFactory.create_exporter('CSV')
        self.assertIsInstance(exp, CSVExporter)
        
        data = [{'col1': 'val1', 'col2': 'val2'}]
        output = exp.export(data)
        self.assertIn('col1,col2', output)
        self.assertIn('val1,val2', output)

if __name__ == '__main__':
    unittest.main()
