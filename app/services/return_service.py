from datetime import datetime
from app.models.catalog import BookItemStatus

class ReturnService:
    def __init__(self):
        from app.models.daos.circulation_dao import LoanDAO
        from app.models.daos.catalog_dao import BookItemDAO
        from app.models.daos.hold_dao import HoldDAO
        self.loan_dao = LoanDAO()
        self.item_dao = BookItemDAO()
        self.hold_dao = HoldDAO()

    def p_return_item(self, barcode, return_condition='GOOD'):
        # ... logic ...
        # logic continues ...
        # (This tool is for single block replacement, so I will target imports and specific usage lines separately or use multi_replace if they are scattered)
        pass
from app.models.circulation import LoanStatus
from app.models.daos.circulation_dao import LoanDAO
from app.models.daos.catalog_dao import ItemDAO
from app.services.circulation_policy import StandardFineStrategy

class ReturnService:
    def __init__(self):
        self.loan_dao = LoanDAO()
        self.item_dao = ItemDAO()
        self.fine_strategy = StandardFineStrategy()

    def process_return(self, item_barcode):
        # 1. Find active loan
        loan = self.loan_dao.find_active_loan(item_barcode)
        if not loan:
            return None, "No active loan found for this item"

        # 2. Calculate return details
        now = datetime.utcnow()
        loan.return_date = now
        loan.status = LoanStatus.RETURNED
        
        # 3. Calculate Fine
        if now > loan.due_date:
            days_overdue = (now - loan.due_date).days
            loan.fine_amount = self.fine_strategy.calculate_fine(days_overdue)
            # Update member's total fines
            loan.member.total_fines = (loan.member.total_fines or 0.0) + loan.fine_amount
        
        self.loan_dao.save(loan)

        # 4. Update Item Status & Check for Holds (Trap Hold)
        item = self.item_dao.find_by_barcode(item_barcode)
        
        # Check if there are any holds waiting for this book
        from app.services.hold_service import HoldService
        hold_service = HoldService()
        
        trapped_hold, trapped_item = hold_service.process_return_for_holds(
            loan.book_item.biblio_id, 
            item
        )
        
        if trapped_hold:
            # Item was trapped for a hold - status already set to ON_HOLD_SHELF
            self.item_dao.save(item)
            return {
                'loan_id': loan.id, 
                'fine': loan.fine_amount,
                'hold_trapped': True,
                'hold_member': trapped_hold.member.full_name
            }, None
        else:
            # No holds waiting - return to shelf normally
            item.status = BookItemStatus.AVAILABLE
            self.item_dao.save(item)
            return {'loan_id': loan.id, 'fine': loan.fine_amount, 'hold_trapped': False}, None
