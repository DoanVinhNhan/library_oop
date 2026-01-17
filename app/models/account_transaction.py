"""
Account Transaction Model - Tracks all fine-related transactions
"""
from app import db
from datetime import datetime
from enum import Enum

class TransactionType(Enum):
    FINE = "FINE"           # Fine charged
    PAYMENT = "PAYMENT"     # Fine payment
    WAIVE = "WAIVE"         # Fine waived by admin

class AccountTransaction(db.Model):
    __tablename__ = 'account_transactions'
    
    id = db.Column(db.Integer, primary_key=True)
    member_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Transaction details
    transaction_type = db.Column(db.String(20), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    
    # Related loan (for FINE transactions)
    loan_id = db.Column(db.Integer, db.ForeignKey('loans.id'), nullable=True)
    
    # For WAIVE transactions
    reason = db.Column(db.String(500), nullable=True)
    waived_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    
    # Timestamp
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    
    # Relationships
    member = db.relationship('User', foreign_keys=[member_id], backref='transactions')
    waived_by_user = db.relationship('User', foreign_keys=[waived_by])
    loan = db.relationship('Loan', backref='transactions')
    
    def __repr__(self):
        return f'<Transaction {self.id}: {self.transaction_type} {self.amount} for Member {self.member_id}>'
    
    def to_dict(self):
        """Convert to dictionary for JSON response"""
        return {
            'id': self.id,
            'member_id': self.member_id,
            'transaction_type': self.transaction_type,
            'amount': self.amount,
            'loan_id': self.loan_id,
            'reason': self.reason,
            'waived_by': self.waived_by,
            'waived_by_name': self.waived_by_user.full_name if self.waived_by_user else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
