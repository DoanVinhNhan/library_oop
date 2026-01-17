from abc import ABC, abstractmethod
import csv
import io
import uuid
from app.models.catalog import Biblio

class ImportStrategy(ABC):
    """Abstract Strategy for Importing Data"""
    @abstractmethod
    def parse(self, file_stream):
        """
        Parse file stream and return logic to add books.
        Returns: (count, errors)
        """
        pass

class CSVImportStrategy(ImportStrategy):
    """Strategy for importing books from CSV"""
    
    def __init__(self, catalog_service):
        self.catalog_service = catalog_service
    
    def parse(self, file_stream):
        if isinstance(file_stream, bytes):
            file_stream = file_stream.decode('utf-8')
            
        reader = csv.DictReader(io.StringIO(file_stream))
        
        count = 0
        errors = []
        
        for row in reader:
            try:
                # 1. Create or Find Biblio
                biblio = Biblio(
                    title=row.get('Title'),
                    author=row.get('Author'),
                    isbn=row.get('ISBN'),
                    publisher=row.get('Publisher')
                )
                # Ideally, we should check if ISBN exists and update or skip
                # But kept simple as per previous logic for now
                self.catalog_service.biblio_dao.save(biblio)
                
                # 2. Add Copies
                try:
                    num_copies = int(row.get('CopiesCount', 1))
                except:
                    num_copies = 1
                    
                for _ in range(num_copies):
                    # Auto-generate barcode if bulk import
                    # Format: ISBN-UUID-Prefix
                    barcode = f"{biblio.isbn or 'BK'}-{str(uuid.uuid4())[:6]}"
                    self.catalog_service.add_book_item(biblio.id, barcode)
                    
                count += 1
            except Exception as e:
                errors.append(f"Row error: {str(e)}")
                
        return count, errors

class ImportFactory:
    """Factory to create Import Strategy based on file extension"""
    
    def __init__(self, catalog_service):
        self.catalog_service = catalog_service
        
    def get_strategy(self, filename):
        """Return appropriate strategy or None"""
        if filename.lower().endswith('.csv'):
            return CSVImportStrategy(self.catalog_service)
        # Future: elif filename.endswith('.xls'): ...
        return None
