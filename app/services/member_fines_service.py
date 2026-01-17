from datetime import datetime
from app.models.daos.circulation_dao import LoanDAO
from app.models.daos.user_dao import MemberDAO
from app.services.circulation_policy import StandardFineStrategy

class MemberFinesService:
    """
    Service to calculate pending fines for members with active overdue loans.
    This provides dynamic calculation without modifying the database until books are returned.
    """
    
    def __init__(self):
        self.loan_dao = LoanDAO()
        self.member_dao = MemberDAO()
        self.fine_strategy = StandardFineStrategy()
    
    def calculate_pending_fines(self, member_id):
        """
        Calculate total pending fines for all active overdue loans of a member.
        
        Args:
            member_id: The ID of the member
            
        Returns:
            float: Total pending fines amount (0 if no overdue loans)
        """
        active_loans = self.loan_dao.find_active_loans_by_member(member_id)
        now = datetime.utcnow()
        total_pending = 0.0
        
        for loan in active_loans:
            if now > loan.due_date:
                days_overdue = (now - loan.due_date).days
                fine = self.fine_strategy.calculate_fine(days_overdue)
                total_pending += fine
        
        return total_pending
    
    def calculate_total_fines(self, member_id):
        """
        Calculate total fines including both stored fines and pending fines.
        
        Args:
            member_id: The ID of the member
            
        Returns:
            dict: {
                'total_fines': float,      # Stored fines from database
                'pending_fines': float,    # Calculated pending fines
                'total_display': float     # Sum of both
            }
        """
        member = self.member_dao.find_by_id(member_id)
        if not member:
            return {
                'total_fines': 0.0,
                'pending_fines': 0.0,
                'total_display': 0.0
            }
        
        stored_fines = member.total_fines or 0.0
        pending_fines = self.calculate_pending_fines(member_id)
        
        return {
            'total_fines': stored_fines,
            'pending_fines': pending_fines,
            'total_display': stored_fines + pending_fines
        }
    
    def get_overdue_loan_details(self, member_id):
        """
        Get detailed information about each overdue loan and its calculated fine.
        
        Args:
            member_id: The ID of the member
            
        Returns:
            list: List of dicts with loan details and calculated fines
        """
        active_loans = self.loan_dao.find_active_loans_by_member(member_id)
        now = datetime.utcnow()
        overdue_details = []
        
        for loan in active_loans:
            if now > loan.due_date:
                days_overdue = (now - loan.due_date).days
                fine = self.fine_strategy.calculate_fine(days_overdue)
                
                overdue_details.append({
                    'loan_id': loan.id,
                    'item_barcode': loan.item_barcode,
                    'due_date': loan.due_date,
                    'days_overdue': days_overdue,
                    'fine_amount': fine
                })
        
        return overdue_details
