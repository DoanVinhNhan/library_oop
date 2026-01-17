"""
Hold DAO - Data Access Object for Hold operations
"""
from app.models.hold import Hold, HoldStatus
from app import db
from datetime import datetime
from sqlalchemy import and_

class HoldDAO:
    """Data access layer for Hold operations"""
    
    def create_hold(self, member_id, biblio_id):
        """Create a new hold request and add to queue"""
        # Get current queue position (max position + 1)
        max_position = db.session.query(db.func.max(Hold.queue_position))\
            .filter(
                Hold.biblio_id == biblio_id,
                Hold.status.in_([HoldStatus.PENDING.value, HoldStatus.READY.value])
            ).scalar()
        
        queue_position = (max_position or 0) + 1
        
        hold = Hold(
            member_id=member_id,
            biblio_id=biblio_id,
            queue_position=queue_position,
            status=HoldStatus.PENDING.value
        )
        
        db.session.add(hold)
        db.session.commit()
        return hold
    
    def get_by_id(self, hold_id):
        """Get hold by ID"""
        return Hold.query.get(hold_id)
    
    def get_member_holds(self, member_id, active_only=False):
        """Get all holds for a member"""
        query = Hold.query.filter_by(member_id=member_id)
        
        if active_only:
            query = query.filter(
                Hold.status.in_([HoldStatus.PENDING.value, HoldStatus.READY.value])
            )
        
        return query.order_by(Hold.request_date.desc()).all()
    
    def get_biblio_holds(self, biblio_id, active_only=True):
        """Get all holds for a biblio"""
        query = Hold.query.filter_by(biblio_id=biblio_id)
        
        if active_only:
            query = query.filter(
                Hold.status.in_([HoldStatus.PENDING.value, HoldStatus.READY.value])
            )
        
        return query.order_by(Hold.queue_position).all()
    
    def get_next_waiting_hold(self, biblio_id):
        """Get the first PENDING hold in queue for a biblio"""
        return Hold.query.filter(
            and_(
                Hold.biblio_id == biblio_id,
                Hold.status == HoldStatus.PENDING.value
            )
        ).order_by(Hold.queue_position).first()
    
    def get_ready_holds(self):
        """Get all holds that are READY for pickup"""
        return Hold.query.filter_by(status=HoldStatus.READY.value).all()
    
    def get_expired_holds(self):
        """Get holds that have expired (READY but past expiry_date)"""
        now = datetime.utcnow()
        return Hold.query.filter(
            and_(
                Hold.status == HoldStatus.READY.value,
                Hold.expiry_date < now
            )
        ).all()
    
    def cancel_hold(self, hold_id):
        """Cancel a hold and reorder queue"""
        hold = self.get_by_id(hold_id)
        if not hold:
            return None, "Hold not found"
        
        if not hold.is_active():
            return None, "Hold is not active"
        
        biblio_id = hold.biblio_id
        old_position = hold.queue_position
        
        # Mark as cancelled
        hold.mark_as_cancelled()
        
        # Reorder queue - decrement positions of holds after this one
        holds_to_update = Hold.query.filter(
            and_(
                Hold.biblio_id == biblio_id,
                Hold.queue_position > old_position,
                Hold.status.in_([HoldStatus.PENDING.value, HoldStatus.READY.value])
            )
        ).all()
        
        for h in holds_to_update:
            h.queue_position -= 1
        
        db.session.commit()
        return hold, None
    
    def update_status(self, hold_id, new_status):
        """Update hold status"""
        hold = self.get_by_id(hold_id)
        if not hold:
            return None, "Hold not found"
        
        hold.status = new_status
        db.session.commit()
        return hold, None
    
    def save(self, hold):
        """Save hold changes"""
        db.session.add(hold)
        db.session.commit()
        return hold
    
    def count_active_holds_for_biblio(self, biblio_id):
        """Count active holds for a biblio"""
        return Hold.query.filter(
            and_(
                Hold.biblio_id == biblio_id,
                Hold.status.in_([HoldStatus.PENDING.value, HoldStatus.READY.value])
            )
        ).count()
    
    def has_active_hold(self, member_id, biblio_id):
        """Check if member already has an active hold for this biblio"""
        return Hold.query.filter(
            and_(
                Hold.member_id == member_id,
                Hold.biblio_id == biblio_id,
                Hold.status.in_([HoldStatus.PENDING.value, HoldStatus.READY.value])
            )
        ).first() is not None
