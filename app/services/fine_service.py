from datetime import datetime
from app.models import db

class AccountTransaction(db.Model):
    __tablename__ = 'transactions'
    
    id = db.Column(db.Integer, primary_key=True)
    member_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    type = db.Column(db.String(20)) # FINE, PAYMENT
    date = db.Column(db.DateTime, default=datetime.utcnow)
    description = db.Column(db.String(255))

class FineService:
    def pay_fine(self, member_id, amount):
        from app.models.daos.user_dao import MemberDAO
        dao = MemberDAO()
        member = dao.find_by_id(member_id)
        
        if not member:
            return "Member not found"
            
        # Record Transaction
        tx = AccountTransaction(
            member_id=member_id,
            amount=amount,
            type='PAYMENT',
            description='Fine Payment'
        )
        db.session.add(tx)
        
        # Update Member Balance
        if member.total_fines >= amount:
            member.total_fines -= amount
        else:
            member.total_fines = 0.0
            
        db.session.commit()
        return None
