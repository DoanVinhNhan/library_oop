from sqlalchemy import text
from app.models import db

class AnalyticsDAO:
    def get_top_borrowed_books(self, limit=10):
        # Raw SQL for performance aggregation
        sql = text("""
            SELECT b.title, COUNT(l.id) as loan_count
            FROM loops l
            JOIN book_items i ON l.item_barcode = i.barcode
            JOIN biblios b ON i.biblio_id = b.id
            GROUP BY b.id, b.title
            ORDER BY loan_count DESC
            LIMIT :limit
        """)
        result = db.session.execute(sql, {'limit': limit}).fetchall()
        return [{'title': r[0], 'count': r[1]} for r in result]

    def get_overdue_stats(self):
        sql = text("""
            SELECT COUNT(*) FROM loans WHERE status = 'ACTIVE' AND due_date < :now
        """)
        from datetime import datetime
        result = db.session.execute(sql, {'now': datetime.utcnow()}).scalar()
        return result
