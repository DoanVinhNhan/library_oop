from datetime import datetime
from app.models import db

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    full_name = db.Column(db.String(100))
    role = db.Column(db.String(20), nullable=False)  # 'MEMBER', 'LIBRARIAN', 'ADMIN'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='ACTIVE') # ACTIVE, BLOCKED

    __mapper_args__ = {
        'polymorphic_identity': 'user',
        'polymorphic_on': role
    }

class Member(User):
    __mapper_args__ = {
        'polymorphic_identity': 'MEMBER',
    }
    
    card_number = db.Column(db.String(20), unique=True, nullable=True) # Could be derived from ID
    expiry_date = db.Column(db.DateTime)
    total_fines = db.Column(db.Float, default=0.0)
    
    # Notification Preferences
    notify_overdue = db.Column(db.Boolean, default=True)
    notify_hold_ready = db.Column(db.Boolean, default=True)
    notify_due_soon = db.Column(db.Boolean, default=True)

class Librarian(User):
    __mapper_args__ = {
        'polymorphic_identity': 'LIBRARIAN',
    }
    
    employee_id = db.Column(db.String(20))

class Admin(User):
    __mapper_args__ = {
        'polymorphic_identity': 'ADMIN',
    }
