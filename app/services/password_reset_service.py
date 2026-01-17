from datetime import datetime, timedelta
import secrets
import hashlib
from app.models import db
from app.models.user import User
from app.models.daos.user_dao import AccountDAO

class PasswordResetToken(db.Model):
    """Model to store password reset tokens"""
    __tablename__ = 'password_reset_tokens'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    token_hash = db.Column(db.String(128), nullable=False, unique=True)
    expires_at = db.Column(db.DateTime, nullable=False)
    used = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref='reset_tokens')

class PasswordResetService:
    """
    Service to handle password reset functionality.
    """
    
    def __init__(self):
        self.account_dao = AccountDAO()
        self.token_expiry_hours = 24
    
    def request_reset(self, email):
        """
        Generate a password reset token for the user with given email.
        
        Args:
            email: User's email address
            
        Returns:
            tuple: (token_string, error_message)
        """
        # Find user by email
        user = User.query.filter_by(email=email).first()
        if not user:
            # Don't reveal if email exists for security
            return None, None
        
        # Generate secure random token
        token = secrets.token_urlsafe(32)
        token_hash = hashlib.sha256(token.encode()).hexdigest()
        
        # Create token record
        reset_token = PasswordResetToken(
            user_id=user.id,
            token_hash=token_hash,
            expires_at=datetime.utcnow() + timedelta(hours=self.token_expiry_hours)
        )
        
        db.session.add(reset_token)
        db.session.commit()
        
        # In a real application, send email here
        # For now, we'll log to console
        print(f"[PASSWORD RESET] Token for {email}: {token}")
        print(f"[PASSWORD RESET] Reset link: /reset-password?token={token}")
        
        return token, None
    
    def verify_token(self, token):
        """
        Verify if a reset token is valid.
        
        Args:
            token: The reset token string
            
        Returns:
            tuple: (user, error_message)
        """
        token_hash = hashlib.sha256(token.encode()).hexdigest()
        
        reset_token = PasswordResetToken.query.filter_by(
            token_hash=token_hash,
            used=False
        ).first()
        
        if not reset_token:
            return None, "Invalid or expired reset token"
        
        if datetime.utcnow() > reset_token.expires_at:
            return None, "Reset token has expired"
        
        return reset_token.user, None
    
    def reset_password(self, token, new_password):
        """
        Reset user's password using a valid token.
        
        Args:
            token: The reset token string
            new_password: New password to set
            
        Returns:
            tuple: (success, error_message)
        """
        # Validate password policy
        from app.services.password_policy import PasswordPolicy
        is_valid, policy_error = PasswordPolicy.validate(new_password)
        if not is_valid:
            return False, policy_error
        
        user, error = self.verify_token(token)
        if error:
            return False, error
        
        # Update password
        from werkzeug.security import generate_password_hash
        user.password_hash = generate_password_hash(new_password)
        
        # Mark token as used
        token_hash = hashlib.sha256(token.encode()).hexdigest()
        reset_token = PasswordResetToken.query.filter_by(token_hash=token_hash).first()
        reset_token.used = True
        
        db.session.commit()
        
        return True, None
    
    def change_password(self, user_id, current_password, new_password):
        """
        Change user's password after verifying current password.
        
        Args:
            user_id: User's ID
            current_password: Current password for verification
            new_password: New password to set
            
        Returns:
            tuple: (success, error_message)
        """
        # Validate password policy
        from app.services.password_policy import PasswordPolicy
        is_valid, policy_error = PasswordPolicy.validate(new_password)
        if not is_valid:
            return False, policy_error
        
        user = self.account_dao.find_by_id(user_id)
        if not user:
            return False, "User not found"
        
        # Verify current password
        from werkzeug.security import check_password_hash
        if not check_password_hash(user.password_hash, current_password):
            return False, "Current password is incorrect"
        
        # Update to new password
        from werkzeug.security import generate_password_hash
        user.password_hash = generate_password_hash(new_password)
        
        self.account_dao.save(user)
        
        return True, None
