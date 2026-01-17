from app.models.daos.user_dao import MemberDAO, AccountDAO
from app.services.user_factory import UserFactory
from app.services.auth_service import AuthService

class MemberService:
    def __init__(self):
        self.member_dao = MemberDAO()
        self.account_dao = AccountDAO()

    def register_member(self, data):
        # Validate unique email/username
        if self.account_dao.find_by_username(data['username']):
            return None, "Username already exists"
        if self.account_dao.find_by_email(data['email']):
            return None, "Email already exists"

        # Hash password
        pw_hash = AuthService.hash_password(data['password'])
        
        # Create Member using Factory
        # Note: In real app, we might set expiry date here based on policy
        member = UserFactory.create_user(
            data.get('role', 'MEMBER'),
            username=data['username'],
            email=data['email'],
            password_hash=pw_hash,
            full_name=data.get('full_name'),
            card_number=data.get('card_number'),
            employee_id=data.get('employee_id')
        )
        
        self.member_dao.save(member)
        return member, None

    def get_all_members(self):
        return self.member_dao.find_all_members()

    def block_member(self, member_id):
        member = self.member_dao.find_by_id(member_id)
        if not member:
            return None, "Member not found"
        
        # Toggle status
        if member.status == 'BLOCKED':
            member.status = 'ACTIVE'
        else:
            member.status = 'BLOCKED'
            
        self.member_dao.save(member)
        return member, None

    def pay_fine(self, member_id, amount=None):
        """
        Pay member's fine. If amount is None, pays all fines.
        
        Args:
            member_id: Member ID
            amount: Amount to pay (optional, pays all if None)
            
        Returns:
            tuple: (member, error_message)
        """
        member = self.member_dao.find_by_id(member_id)
        if not member:
            return None, "Member not found"
        
        current_fines = member.total_fines or 0.0
        
        if amount is None:
            # Pay all fines
            payment_amount = current_fines
            member.total_fines = 0.0
        else:
            # Validate amount
            if amount <= 0:
                return None, "Payment amount must be greater than 0"
            if amount > current_fines:
                return None, f"Payment amount ({amount}) exceeds total fines ({current_fines})"
            
            # Deduct amount from total fines
            payment_amount = amount
            member.total_fines = current_fines - amount
        
        self.member_dao.save(member)
        
        # Record transaction
        from app.models.daos.transaction_dao import TransactionDAO
        from app.models.account_transaction import TransactionType
        transaction_dao = TransactionDAO()
        transaction_dao.create_transaction(
            member_id=member_id,
            transaction_type=TransactionType.PAYMENT.value,
            amount=payment_amount
        )
        
        return member, None
    
    def waive_fine(self, member_id, amount, reason, waived_by_admin_id):
        """
        Waive member's fine (Admin only)
        
        Args:
            member_id: Member ID
            amount: Amount to waive
            reason: Reason for waiving
            waived_by_admin_id: Admin user ID who is waiving
            
        Returns:
            tuple: (member, error_message)
        """
        member = self.member_dao.find_by_id(member_id)
        if not member:
            return None, "Member not found"
        
        current_fines = member.total_fines or 0.0
        
        # Validate amount
        if amount <= 0:
            return None, "Waive amount must be greater than 0"
        if amount > current_fines:
            return None, f"Waive amount ({amount}) exceeds total fines ({current_fines})"
        
        # Deduct waived amount from total fines
        member.total_fines = current_fines - amount
        self.member_dao.save(member)
        
        # Record waive transaction
        from app.models.daos.transaction_dao import TransactionDAO
        from app.models.account_transaction import TransactionType
        transaction_dao = TransactionDAO()
        transaction_dao.create_transaction(
            member_id=member_id,
            transaction_type=TransactionType.WAIVE.value,
            amount=amount,
            reason=reason,
            waived_by=waived_by_admin_id
        )
        
        return member, None
    
    def get_member_transactions(self, member_id, limit=None):
        """Get transaction history for a member"""
        from app.models.daos.transaction_dao import TransactionDAO
        transaction_dao = TransactionDAO()
        return transaction_dao.get_member_transactions(member_id, limit)
