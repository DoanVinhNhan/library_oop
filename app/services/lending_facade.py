"""
Lending Facade - Simplified interface for lending operations
Implements Facade Pattern to simplify complex lending workflows
"""
from app.services.circulation_policy import CirculationPolicy
from app.models.daos.circulation_dao import LoanDAO
from app.models.daos.catalog_dao import ItemDAO
from app.models.daos.user_dao import MemberDAO
from app.models.circulation import Loan, LoanStatus
from app.models.catalog import BookItemStatus
from app import db
from datetime import datetime, timedelta

class LendingFacade:
    """
    Facade pattern for lending operations
    Simplifies complex interactions between multiple services
    """
    
    def __init__(self):
        self.policy = CirculationPolicy()
        self.loan_dao = LoanDAO()
        self.item_dao = ItemDAO()
        self.member_dao = MemberDAO()
    
    def checkout_book(self, member_id, item_barcode):
        """
        Simplified checkout - handles all validation and business logic
        
        Args:
            member_id: Member ID
            item_barcode: Item barcode
            
        Returns:
            tuple: (loan, error_message)
        """
        # 1. Validate member
        member = self.member_dao.find_by_id(member_id)
        if not member:
            return None, "Member not found"
        
        if not self.policy.can_borrow(member):
            return None, "Member cannot borrow (blocked or has fines)"
        
        # 2. Validate item
        item = self.item_dao.find_by_barcode(item_barcode)
        if not item:
            return None, "Item not found"
        
        if item.status != BookItemStatus.AVAILABLE.value:
            return None, f"Item not available (status: {item.status})"
        
        # 3. Check borrowing limits
        active_loans = self.loan_dao.find_all_loans_by_member(member_id)
        active_count = len([l for l in active_loans if l.status == LoanStatus.ACTIVE.value])
        
        if active_count >= self.policy.max_books_per_member:
            return None, f"Maximum books limit reached ({self.policy.max_books_per_member})"
        
        # 4. Create loan
        loan_period = self.policy.get_loan_period(member.role)
        
        loan = Loan(
            member_id=member_id,
            item_barcode=item_barcode,
            loan_date=datetime.utcnow(),
            due_date=datetime.utcnow() + timedelta(days=loan_period),
            status=LoanStatus.ACTIVE.value
        )
        
        # 5. Update item status
        item.status = BookItemStatus.LOANED.value
        
        # 6. Save changes
        db.session.add(loan)
        db.session.commit()
        
        return loan, None
    
    def return_book(self, item_barcode):
        """
        Simplified return - handles all return logic
        
        Args:
            item_barcode: Item barcode
            
        Returns:
            tuple: (result_dict, error_message)
        """
        # 1. Find active loan
        loan = self.loan_dao.find_active_loan(item_barcode)
        if not loan:
            return None, "No active loan found for this item"
        
        # 2. Process return
        now = datetime.utcnow()
        loan.return_date = now
        loan.status = LoanStatus.RETURNED.value
        
        # 3. Calculate fine if overdue
        fine_amount = 0
        if now > loan.due_date:
            days_overdue = (now - loan.due_date).days
            fine_amount = self.policy.fine_strategy.calculate_fine(days_overdue)
            loan.fine_amount = fine_amount
            loan.member.total_fines = (loan.member.total_fines or 0) + fine_amount
        
        # 4. Update item status
        item = self.item_dao.find_by_barcode(item_barcode)
        item.status = BookItemStatus.AVAILABLE.value
        
        # 5. Check for holds (trap hold)
        from app.services.hold_service import HoldService
        hold_service = HoldService()
        trapped_hold, _ = hold_service.process_return_for_holds(
            loan.book_item.biblio_id, 
            item
        )
        
        # 6. Save changes
        db.session.commit()
        
        return {
            'loan_id': loan.id,
            'fine': fine_amount,
            'hold_trapped': trapped_hold is not None,
            'hold_member': trapped_hold.member.full_name if trapped_hold else None
        }, None
    
    def renew_book(self, loan_id):
        """
        Simplified renew - handles all renewal logic
        
        Args:
            loan_id: Loan ID
            
        Returns:
            tuple: (loan, error_message)
        """
        # 1. Find loan
        loan = self.loan_dao.find_by_id(loan_id)
        if not loan or loan.status != LoanStatus.ACTIVE.value:
            return None, "Active loan not found"
        
        # 2. Check if renewable
        if not self.policy.can_renew(loan):
            return None, "Loan cannot be renewed (max renewals reached or overdue)"
        
        # 3. Check for holds
        from app.services.hold_service import HoldService
        hold_service = HoldService()
        holds = hold_service.get_biblio_holds(loan.book_item.biblio_id)
        
        if holds:
            return None, "Cannot renew - book has holds waiting"
        
        # 4. Extend due date
        loan_period = self.policy.get_loan_period(loan.member.role)
        loan.due_date = datetime.utcnow() + timedelta(days=loan_period)
        loan.renewal_count = (loan.renewal_count or 0) + 1
        
        # 5. Save changes
        db.session.commit()
        
        return loan, None
