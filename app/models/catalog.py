import enum
from datetime import datetime
from app.models import db

class BookItemStatus(str, enum.Enum):
    AVAILABLE = 'AVAILABLE'
    LOANED = 'LOANED'
    LOST = 'LOST'
    ON_HOLD_SHELF = 'ON_HOLD_SHELF'
    DAMAGED = 'DAMAGED'

class Biblio(db.Model):
    __tablename__ = 'biblios'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    author = db.Column(db.String(255), nullable=False)
    isbn = db.Column(db.String(13), unique=True)
    publisher = db.Column(db.String(255))
    publication_year = db.Column(db.Integer)
    
    # Extended fields
    description = db.Column(db.Text)  # Book summary/synopsis
    language = db.Column(db.String(50), default='Vietnamese')
    pages = db.Column(db.Integer)  # Number of pages
    category = db.Column(db.String(100))  # Genre/Category (Fiction, Non-fiction, etc.)
    cover_image_url = db.Column(db.String(500))  # URL to cover image
    edition = db.Column(db.String(50))  # Edition information
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    items = db.relationship('BookItem', backref='biblio', lazy=True)
    
    def __repr__(self):
        return f'<Biblio {self.id}: {self.title} by {self.author}>'

class BookItem(db.Model):
    __tablename__ = 'book_items'
    
    id = db.Column(db.Integer, primary_key=True)
    barcode = db.Column(db.String(50), unique=True, nullable=False)
    biblio_id = db.Column(db.Integer, db.ForeignKey('biblios.id'), nullable=False)
    status = db.Column(db.Enum(BookItemStatus), default=BookItemStatus.AVAILABLE)
    location = db.Column(db.String(100))
    price = db.Column(db.Float)
    
    def set_status(self, new_status: BookItemStatus):
        """Update status"""
        self.status = new_status
        
    @property
    def state(self):
        """Get state object derived from status"""
        from app.models.item_state import ItemStateManager
        return ItemStateManager.get_state(self.status.value)
        
    def can_checkout(self):
        return self.state.can_checkout()
        
    def can_return(self):
        return self.state.can_return()
        
    def can_hold(self):
        return self.state.can_hold()
