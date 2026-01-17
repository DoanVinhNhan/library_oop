from datetime import datetime
from app.models import db
import enum

class LoanStatus(str, enum.Enum):
    ACTIVE = 'ACTIVE'
    RETURNED = 'RETURNED'
    OVERDUE = 'OVERDUE'

class Loan(db.Model):
    __tablename__ = 'loans'
    
    id = db.Column(db.Integer, primary_key=True)
    member_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    item_barcode = db.Column(db.String(50), db.ForeignKey('book_items.barcode'), nullable=False)
    loan_date = db.Column(db.DateTime, default=datetime.utcnow)
    due_date = db.Column(db.DateTime, nullable=False)
    return_date = db.Column(db.DateTime)
    status = db.Column(db.Enum(LoanStatus), default=LoanStatus.ACTIVE)
    fine_amount = db.Column(db.Float, default=0.0)
    renewal_count = db.Column(db.Integer, default=0)

    # Relationships
    item = db.relationship('BookItem', backref='loans')


