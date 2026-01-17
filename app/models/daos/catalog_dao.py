from app.models import db
from app.models.catalog import Biblio, BookItem, BookItemStatus

class BiblioDAO:
    def find_by_id(self, id):
        return Biblio.query.get(id)

    def find_by_title(self, title_query):
        return Biblio.query.filter(Biblio.title.ilike(f'%{title_query}%')).all()

    def find_by_author(self, author_query):
        return Biblio.query.filter(Biblio.author.ilike(f'%{author_query}%')).all()
        
    def find_by_filters(self, filters):
        query = Biblio.query
        
        if filters.get('title'):
            query = query.filter(Biblio.title.ilike(f"%{filters['title']}%"))
        
        if filters.get('author'):
            query = query.filter(Biblio.author.ilike(f"%{filters['author']}%"))
            
        if filters.get('isbn'):
            query = query.filter(Biblio.isbn.ilike(f"%{filters['isbn']}%"))
            
        if filters.get('category'):
            query = query.filter(Biblio.category.ilike(f"%{filters['category']}%"))
            
        if filters.get('publication_year'):
            try:
                year = int(filters['publication_year'])
                query = query.filter(Biblio.publication_year == year)
            except ValueError:
                pass
                
        return query.all()

    def save(self, biblio):
        db.session.add(biblio)
        db.session.commit()
        return biblio
    
    def delete(self, biblio):
        db.session.delete(biblio)
        db.session.commit()

class ItemDAO:
    def find_by_barcode(self, barcode):
        return BookItem.query.filter_by(barcode=barcode).first()
    
    def count_available_copies(self, biblio_id):
        return BookItem.query.filter_by(biblio_id=biblio_id, status=BookItemStatus.AVAILABLE).count()

    def save(self, item):
        db.session.add(item)
        db.session.commit()
