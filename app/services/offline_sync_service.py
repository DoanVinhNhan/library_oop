"""
Offline Sync Service - Handles synchronization of offline transactions
"""
from app import db
from app.models.circulation import Loan, LoanStatus
from app.models.catalog import BookItemStatus
from app.models.daos.circulation_dao import LoanDAO
from app.models.daos.catalog_dao import ItemDAO
from app.services.circulation_policy import StandardFineStrategy
from datetime import datetime
import json

class OfflineSyncService:
    """Service for handling offline transaction synchronization"""
    
    def __init__(self):
        self.loan_dao = LoanDAO()
        self.item_dao = ItemDAO()
        self.fine_strategy = StandardFineStrategy()
    
    def sync_checkouts(self, offline_transactions):
        """
        Sync offline checkout transactions
        
        Args:
            offline_transactions: List of offline transaction dicts
            
        Returns:
            dict: Sync results with success/failure counts
        """
        results = {
            'success': [],
            'failed': [],
            'total': len(offline_transactions)
        }
        
        for txn in offline_transactions:
            try:
                # Validate transaction
                if not self._validate_checkout_txn(txn):
                    results['failed'].append({
                        'transaction': txn,
                        'error': 'Invalid transaction data'
                    })
                    continue
                
                # Check if already synced
                existing = self.loan_dao.find_by_id(txn.get('loan_id'))
                if existing:
                    results['failed'].append({
                        'transaction': txn,
                        'error': 'Transaction already synced'
                    })
                    continue
                
                # Create loan record
                loan = Loan(
                    id=txn.get('loan_id'),
                    member_id=txn['member_id'],
                    item_barcode=txn['item_barcode'],
                    loan_date=datetime.fromisoformat(txn['loan_date']),
                    due_date=datetime.fromisoformat(txn['due_date']),
                    status=LoanStatus.ACTIVE.value
                )
                
                db.session.add(loan)
                
                # Update item status
                item = self.item_dao.find_by_barcode(txn['item_barcode'])
                if item:
                    item.status = BookItemStatus.LOANED.value
                
                db.session.commit()
                
                results['success'].append({
                    'transaction': txn,
                    'loan_id': loan.id
                })
                
            except Exception as e:
                db.session.rollback()
                results['failed'].append({
                    'transaction': txn,
                    'error': str(e)
                })
        
        return results
    
    def sync_returns(self, offline_transactions):
        """Sync offline return transactions"""
        results = {
            'success': [],
            'failed': [],
            'total': len(offline_transactions)
        }
        
        for txn in offline_transactions:
            try:
                loan = self.loan_dao.find_by_id(txn.get('loan_id'))
                if not loan:
                    results['failed'].append({
                        'transaction': txn,
                        'error': 'Loan not found'
                    })
                    continue
                
                # Update loan
                loan.return_date = datetime.fromisoformat(txn['return_date'])
                loan.status = LoanStatus.RETURNED.value
                
                # Calculate fine if overdue
                if loan.return_date > loan.due_date:
                    days_overdue = (loan.return_date - loan.due_date).days
                    loan.fine_amount = self.fine_strategy.calculate_fine(days_overdue)
                    loan.member.total_fines = (loan.member.total_fines or 0) + loan.fine_amount
                
                # Update item status
                item = self.item_dao.find_by_barcode(loan.item_barcode)
                if item:
                    item.status = BookItemStatus.AVAILABLE.value
                
                db.session.commit()
                
                results['success'].append({
                    'transaction': txn,
                    'loan_id': loan.id
                })
                
            except Exception as e:
                db.session.rollback()
                results['failed'].append({
                    'transaction': txn,
                    'error': str(e)
                })
        
        return results
    
    def _validate_checkout_txn(self, txn):
        """Validate checkout transaction data"""
        required_fields = ['member_id', 'item_barcode', 'loan_date', 'due_date']
        return all(field in txn for field in required_fields)
    
    def get_sync_status(self):
        """Get current sync status"""
        # This would track pending offline transactions
        # For now, return a simple status
        return {
            'last_sync': datetime.utcnow().isoformat(),
            'pending_checkouts': 0,
            'pending_returns': 0
        }
