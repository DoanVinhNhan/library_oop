from datetime import datetime
from app.models.catalog import BookItemStatus
from app.models.circulation import Loan, LoanStatus
from app.models.daos.user_dao import MemberDAO
from app.models.daos.catalog_dao import ItemDAO
from app.models.daos.circulation_dao import LoanDAO
from app.services.circulation_policy import CirculationPolicy

class LendingFacade:
    """
    Facade Pattern to simplify the Checkout process.
    Coordinates User, Catalog, and Circulation subsystems.
    """
    def __init__(self):
        self.member_dao = MemberDAO()
        self.item_dao = ItemDAO()
        self.loan_dao = LoanDAO()
        self.policy = CirculationPolicy()

    def checkout_book(self, member_id, item_barcode):
        # 1. Verify Member
        member = self.member_dao.find_by_id(member_id)
        if not member:
            return None, "Member not found"
            
        active_loans = self.loan_dao.find_active_loans_by_member(member_id)
        is_eligible, msg = self.policy.is_eligible_for_loan(member, len(active_loans))
        if not is_eligible:
            return None, msg

        # 2. Verify Item
        item = self.item_dao.find_by_barcode(item_barcode)
        if not item:
            return None, "Item not found"
        if item.status != BookItemStatus.AVAILABLE:
            return None, f"Item is {item.status}"

        # 3. Create Loan
        due_date = self.policy.get_due_date(member.role)
        loan = Loan(
            member_id=member_id,
            item_barcode=item_barcode,
            due_date=due_date
        )
        self.loan_dao.save(loan)

        # 4. Update Item State
        item.status = BookItemStatus.LOANED
        self.item_dao.save(item)

        return loan, None

    def place_hold(self, member_id, biblio_id):
        from app.models.hold import Hold, HoldStatus
        from app.models.daos.hold_dao import HoldDAO
        from app.models.daos.catalog_dao import BiblioDAO
        
        # 1. Verify Member
        member = self.member_dao.find_by_id(member_id)
        if not member:
            return None, "Member not found"
            
        # 2. Verify Biblio
        biblio = BiblioDAO().find_by_id(biblio_id)
        if not biblio:
            return None, "Book not found"
            
        # 3. Create Hold
        # In real logic: Check if all copies are loaned first.
        hold_dao = HoldDAO()
        hold = Hold(
            member_id=member_id, 
            biblio_id=biblio_id,
            status=HoldStatus.PENDING.value,
            queue_position=1 # Should use DAO logic, but Facade calls DAO.save?
            # Actually DAO creates it.
        )
        # Re-writing to use DAO properly:
        # The DAO has create_hold method which handles queue position.
        hold = hold_dao.create_hold(member_id, biblio_id)
        # hold_dao.save(hold) # create_hold saves it.
        
        return hold, None

    def renew_loan(self, loan_id):
        loan = self.loan_dao.find_by_id(loan_id)
        if not loan:
            return None, "Loan not found"
        
        if loan.status != LoanStatus.ACTIVE:
            return None, "Loan is not active"
            
        # Check for holds on this book
        from app.models.daos.hold_dao import HoldDAO
        # Need to get biblio_id from item
        item = self.item_dao.find_by_barcode(loan.item_barcode)
        if item:
            holds = HoldDAO().get_queue(item.biblio_id)
            if holds:
                return None, "Cannot renew: Book is on hold by another member"
        
        # Calculate new due date
        # For simplicity, add 14 days or use policy
        from datetime import timedelta
        # In real world, check MAX_RENEWALS
        
        loan.due_date = loan.due_date + timedelta(days=14)
        loan.renewal_count += 1
        self.loan_dao.save(loan)
        
        return loan, None

    def return_book(self, loan_id):
        """
        Process book return with automatic fine calculation.
        """
        loan = self.loan_dao.find_by_id(loan_id)
        if not loan:
            return None, "Loan not found"
        
        if loan.status == LoanStatus.RETURNED:
            return None, "Book already returned"
        
        # Calculate fine if overdue
        from datetime import datetime, timedelta
        from app.services.circulation_policy import StandardFineStrategy
        
        return_date = datetime.utcnow()
        fine_amount = 0.0
        
        if return_date > loan.due_date:
            days_overdue = (return_date - loan.due_date).days
            fine_strategy = StandardFineStrategy()
            fine_amount = fine_strategy.calculate_fine(days_overdue)
            
            # Update member's total fines
            member = self.member_dao.find_by_id(loan.member_id)
            if member:
                member.total_fines = (member.total_fines or 0.0) + fine_amount
                self.member_dao.save(member)
        
        # Update loan record
        loan.return_date = return_date
        loan.status = LoanStatus.RETURNED
        loan.fine_amount = fine_amount
        self.loan_dao.save(loan)
        
        # Update item status
        item = self.item_dao.find_by_barcode(loan.item_barcode)
        if item:
            item.status = BookItemStatus.AVAILABLE
            self.item_dao.save(item)
        
        return loan, None
