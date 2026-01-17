from app.models.catalog import Biblio, BookItem
from app.models.daos.catalog_dao import BiblioDAO, ItemDAO
from app.services.search_strategy import SearchContext, TitleSearchStrategy, AuthorSearchStrategy

class CatalogService:
    def __init__(self):
        self.biblio_dao = BiblioDAO()
        self.item_dao = ItemDAO()

    def add_biblio(self, data):
        biblio = Biblio(
            title=data['title'],
            author=data['author'],
            isbn=data.get('isbn'),
            publisher=data.get('publisher'),
            publication_year=data.get('publication_year'),
            description=data.get('description'),
            language=data.get('language', 'Vietnamese'),
            pages=data.get('pages'),
            category=data.get('category'),
            cover_image_url=data.get('cover_image_url'),
            edition=data.get('edition')
        )
        return self.biblio_dao.save(biblio)

    def update_biblio(self, biblio_id, data):
        biblio = self.biblio_dao.find_by_id(biblio_id)
        if not biblio:
            return None, "Book not found"
            
        # Update basic fields
        if 'title' in data: biblio.title = data['title']
        if 'author' in data: biblio.author = data['author']
        if 'isbn' in data: biblio.isbn = data['isbn']
        if 'publisher' in data: biblio.publisher = data['publisher']
        if 'publication_year' in data: biblio.publication_year = data['publication_year']
        
        # Update extended fields
        if 'description' in data: biblio.description = data['description']
        if 'language' in data: biblio.language = data['language']
        if 'pages' in data: biblio.pages = data['pages']
        if 'category' in data: biblio.category = data['category']
        if 'cover_image_url' in data: biblio.cover_image_url = data['cover_image_url']
        if 'edition' in data: biblio.edition = data['edition']
        
        self.biblio_dao.save(biblio)
        return biblio, None

    def delete_biblio(self, biblio_id):
        biblio = self.biblio_dao.find_by_id(biblio_id)
        if not biblio:
            return "Book not found"
        
        # Check active loans? For simplicity, we assume cascading delete or manual cleanup.
        # Ideally, check if any items are on loan.
        # items = biblio.items
        # for item in items: ...
        
        try:
            self.biblio_dao.delete(biblio)
            return None
        except Exception as e:
            return str(e)

    def add_book_item(self, biblio_id, barcode, location=None):
        if self.item_dao.find_by_barcode(barcode):
            return None, "Barcode already exists"
        
        item = BookItem(biblio_id=biblio_id, barcode=barcode, location=location)
        self.item_dao.save(item)
        return item, None

    def search_books(self, query, strategy_type='TITLE'):
        if strategy_type == 'AUTHOR':
            strategy = AuthorSearchStrategy()
        else:
            strategy = TitleSearchStrategy()
            
        context = SearchContext(strategy)
        results = context.execute_search(query)
        
        return self._format_results(results)

    def search_books_advanced(self, filters):
        """
        Search books with multiple filters
        
        Args:
            filters: dict with keys 'title', 'author', 'isbn', 'category', 'year'
        """
        results = self.biblio_dao.find_by_filters(filters)
        return self._format_results(results)

    def _format_results(self, results):
        output = []
        for b in results:
            avail = self.item_dao.count_available_copies(b.id)
            output.append({
                'id': b.id,
                'title': b.title,
                'author': b.author,
                'isbn': b.isbn,
                'category': b.category,
                'publication_year': b.publication_year,
                'cover_image_url': b.cover_image_url,
                'available_copies': avail
            })
        return output


    def bulk_import(self, file_stream, filename='import.csv'):
        """
        Imports books using Factory Pattern
        """
        from app.services.import_factory import ImportFactory
        
        factory = ImportFactory(self)
        strategy = factory.get_strategy(filename)
        
        if not strategy:
            return 0, ["Unsupported file format"]
            
        return strategy.parse(file_stream)
