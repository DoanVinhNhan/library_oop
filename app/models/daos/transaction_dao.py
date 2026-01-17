"""
Transaction DAO - Data Access Object for AccountTransaction
"""
from app.models.account_transaction import AccountTransaction, TransactionType
from app import db
from datetime import datetime

class TransactionDAO:
    """Data access layer for account transactions"""
    
    def create_transaction(self, member_id, transaction_type, amount, loan_id=None, reason=None, waived_by=None):
        """Create a new transaction"""
        transaction = AccountTransaction(
            member_id=member_id,
            transaction_type=transaction_type,
            amount=amount,
            loan_id=loan_id,
            reason=reason,
            waived_by=waived_by
        )
        
        db.session.add(transaction)
        db.session.commit()
        return transaction
    
    def get_member_transactions(self, member_id, limit=None):
        """Get all transactions for a member"""
        query = AccountTransaction.query.filter_by(member_id=member_id)\
            .order_by(AccountTransaction.created_at.desc())
        
        if limit:
            query = query.limit(limit)
        
        return query.all()
    
    def get_transactions_by_type(self, member_id, transaction_type):
        """Get transactions by type for a member"""
        return AccountTransaction.query.filter_by(
            member_id=member_id,
            transaction_type=transaction_type
        ).order_by(AccountTransaction.created_at.desc()).all()
    
    def get_all_transactions(self, start_date=None, end_date=None, transaction_type=None):
        """Get all transactions with optional filters"""
        query = AccountTransaction.query
        
        if start_date:
            query = query.filter(AccountTransaction.created_at >= start_date)
        
        if end_date:
            query = query.filter(AccountTransaction.created_at <= end_date)
        
        if transaction_type:
            query = query.filter_by(transaction_type=transaction_type)
        
        return query.order_by(AccountTransaction.created_at.desc()).all()
    
    def get_total_waived(self, member_id=None):
        """Get total amount waived"""
        query = db.session.query(db.func.sum(AccountTransaction.amount))\
            .filter_by(transaction_type=TransactionType.WAIVE.value)
        
        if member_id:
            query = query.filter_by(member_id=member_id)
        
        result = query.scalar()
        return result or 0.0
    
    def get_total_collected(self, start_date=None, end_date=None):
        """Get total fines collected (payments)"""
        query = db.session.query(db.func.sum(AccountTransaction.amount))\
            .filter_by(transaction_type=TransactionType.PAYMENT.value)
        
        if start_date:
            query = query.filter(AccountTransaction.created_at >= start_date)
        
        if end_date:
            query = query.filter(AccountTransaction.created_at <= end_date)
        
        result = query.scalar()
        return result or 0.0
