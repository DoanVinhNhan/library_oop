"""
Hold Model - Represents a book reservation request
"""
from datetime import datetime, timedelta
from app import db
from enum import Enum

class HoldStatus(Enum):
    PENDING = "PENDING"      # Waiting in queue
    READY = "READY"          # Book is ready for pickup
    CANCELLED = "CANCELLED"  # Hold was cancelled
    EXPIRED = "EXPIRED"      # Hold expired (not picked up in time)
    FULFILLED = "FULFILLED"  # Book was checked out

class Hold(db.Model):
    __tablename__ = 'holds'
    
    id = db.Column(db.Integer, primary_key=True)
    biblio_id = db.Column(db.Integer, db.ForeignKey('biblios.id'), nullable=False)
    member_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Queue management
    request_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    queue_position = db.Column(db.Integer, nullable=False)
    
    # Status tracking
    status = db.Column(db.String(20), nullable=False, default=HoldStatus.PENDING.value)
    
    # When status becomes READY
    ready_date = db.Column(db.DateTime, nullable=True)
    expiry_date = db.Column(db.DateTime, nullable=True)  # Must pickup before this
    
    # Notification tracking
    notification_sent = db.Column(db.Boolean, default=False)
    
    # When fulfilled or cancelled
    completed_date = db.Column(db.DateTime, nullable=True)
    
    # Relationships
    biblio = db.relationship('Biblio', backref='holds')
    member = db.relationship('User', backref='holds')
    
    def __repr__(self):
        return f'<Hold {self.id}: Member {self.member_id} -> Biblio {self.biblio_id} ({self.status})>'
    
    def mark_as_ready(self, pickup_days=7):
        """Mark hold as ready for pickup"""
        self.status = HoldStatus.READY.value
        self.ready_date = datetime.utcnow()
        self.expiry_date = datetime.utcnow() + timedelta(days=pickup_days)
        
    def mark_as_fulfilled(self):
        """Mark hold as fulfilled (book checked out)"""
        self.status = HoldStatus.FULFILLED.value
        self.completed_date = datetime.utcnow()
        
    def mark_as_cancelled(self):
        """Cancel the hold"""
        self.status = HoldStatus.CANCELLED.value
        self.completed_date = datetime.utcnow()
        
    def mark_as_expired(self):
        """Mark hold as expired (not picked up in time)"""
        self.status = HoldStatus.EXPIRED.value
        self.completed_date = datetime.utcnow()
        
    def is_active(self):
        """Check if hold is still active (PENDING or READY)"""
        return self.status in [HoldStatus.PENDING.value, HoldStatus.READY.value]
    
    def to_dict(self):
        """Convert to dictionary for JSON response"""
        return {
            'id': self.id,
            'biblio_id': self.biblio_id,
            'biblio_title': self.biblio.title if self.biblio else None,
            'member_id': self.member_id,
            'member_name': self.member.full_name if self.member else None,
            'request_date': self.request_date.isoformat() if self.request_date else None,
            'queue_position': self.queue_position,
            'status': self.status,
            'ready_date': self.ready_date.isoformat() if self.ready_date else None,
            'expiry_date': self.expiry_date.isoformat() if self.expiry_date else None,
            'notification_sent': self.notification_sent
        }
