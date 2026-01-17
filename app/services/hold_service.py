"""
Hold Service - Business logic for book reservations
"""
from app.models.daos.hold_dao import HoldDAO
from app.models.daos.catalog_dao import BiblioDAO
from app.models.catalog import BookItemStatus
from app.services.notification_service import NotificationService
from datetime import datetime

class HoldService:
    """Business logic for hold/reservation system"""
    
    def __init__(self):
        self.hold_dao = HoldDAO()
        self.biblio_dao = BiblioDAO()
        self.notification_service = NotificationService()
    
    def request_hold(self, member_id, biblio_id):
        """
        Request a hold for a book
        Returns: (hold, error_message)
        """
        # Check if biblio exists
        biblio = self.biblio_dao.find_by_id(biblio_id)
        if not biblio:
            return None, "Book not found"
        
        # Check if member already has an active hold for this book
        if self.hold_dao.has_active_hold(member_id, biblio_id):
            return None, "You already have an active hold for this book"
        
        # Check if any copies are available
        available_count = sum(1 for item in biblio.items 
                            if item.status == BookItemStatus.AVAILABLE.value)
        
        if available_count > 0:
            return None, "Book is available. Please borrow it directly instead of placing a hold."
        
        # Create the hold
        hold = self.hold_dao.create_hold(member_id, biblio_id)
        
        return hold, None
    
    def cancel_hold(self, hold_id, member_id=None):
        """
        Cancel a hold
        If member_id is provided, verify ownership
        Returns: (hold, error_message)
        """
        hold = self.hold_dao.get_by_id(hold_id)
        if not hold:
            return None, "Hold not found"
        
        # Verify ownership if member_id provided
        if member_id and hold.member_id != member_id:
            return None, "You can only cancel your own holds"
        
        return self.hold_dao.cancel_hold(hold_id)
    
    def get_member_holds(self, member_id, active_only=False):
        """Get all holds for a member"""
        return self.hold_dao.get_member_holds(member_id, active_only)
    
    def get_biblio_holds(self, biblio_id):
        """Get all active holds for a biblio"""
        return self.hold_dao.get_biblio_holds(biblio_id, active_only=True)
    
    def process_return_for_holds(self, biblio_id, returned_item):
        """
        Process holds when a book is returned (Trap Hold)
        This is called by ReturnService after a book is returned
        Returns: (hold, item) if trapped, else (None, None)
        """
        # Get next waiting hold
        next_hold = self.hold_dao.get_next_waiting_hold(biblio_id)
        
        if not next_hold:
            # No holds waiting, item goes back to shelf normally
            return None, None
        
        # Trap the hold - mark as READY and set item to ON_HOLD_SHELF
        next_hold.mark_as_ready(pickup_days=7)  # 7 days to pickup
        self.hold_dao.save(next_hold)
        
        # Update item status
        returned_item.status = BookItemStatus.ON_HOLD_SHELF.value
        
        # Send notification to member
        self.notify_hold_ready(next_hold)
        
        return next_hold, returned_item
    
    def notify_hold_ready(self, hold):
        """Send notification that hold is ready for pickup"""
        try:
            self.notification_service.notify_hold_ready(hold)
            hold.notification_sent = True
            self.hold_dao.save(hold)
        except Exception as e:
            print(f"Failed to send hold notification: {e}")
    
    def fulfill_hold(self, hold_id):
        """
        Mark hold as fulfilled (when book is checked out to holder)
        Returns: (hold, error_message)
        """
        hold = self.hold_dao.get_by_id(hold_id)
        if not hold:
            return None, "Hold not found"
        
        if hold.status != "READY":
            return None, "Hold is not ready for pickup"
        
        hold.mark_as_fulfilled()
        self.hold_dao.save(hold)
        
        return hold, None
    
    def process_expired_holds(self):
        """
        Process expired holds (called by scheduler)
        Returns items to shelf and cancels holds
        """
        expired_holds = self.hold_dao.get_expired_holds()
        
        for hold in expired_holds:
            # Mark hold as expired
            hold.mark_as_expired()
            self.hold_dao.save(hold)
            
            # Find the item that was on hold shelf
            for item in hold.biblio.items:
                if item.status == BookItemStatus.ON_HOLD_SHELF.value:
                    # Check if there's another hold waiting
                    next_hold = self.hold_dao.get_next_waiting_hold(hold.biblio_id)
                    if next_hold:
                        # Trap for next person
                        next_hold.mark_as_ready()
                        self.hold_dao.save(next_hold)
                        self.notify_hold_ready(next_hold)
                    else:
                        # No more holds, return to shelf
                        item.status = BookItemStatus.AVAILABLE.value
                    break
        
        return len(expired_holds)
    
    def get_hold_statistics(self):
        """Get statistics about holds"""
        all_holds = self.hold_dao.get_ready_holds()
        
        return {
            'total_ready': len(all_holds),
            'pending_count': len([h for h in all_holds if h.status == 'PENDING']),
            'ready_count': len([h for h in all_holds if h.status == 'READY'])
        }
