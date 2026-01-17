import bcrypt
from app.models.daos.user_dao import AccountDAO
from app.infrastructure.session_manager import SessionManager
from app.infrastructure.audit_log_service import AuditLogService

class AuthService:
    def __init__(self):
        self.account_dao = AccountDAO()
        self.session_manager = SessionManager()
        self.audit_service = AuditLogService()

    def login(self, username, password):
        user = self.account_dao.find_by_username(username)
        if user and self._verify_password(password, user.password_hash):
            if user.status != 'ACTIVE':
                return None, "Account is blocked"
            
            # Create session
            session_id = self.session_manager.create_session(user.id, user.role)
            self.audit_service.log_action('LOGIN', user.id, 'User logged in successfully')
            return session_id, None
        
        self.audit_service.log_action('LOGIN_FAIL', username, 'Invalid credentials')
        return None, "Invalid username or password"

    def _verify_password(self, plain_password, hashed_password):
        return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))

    @staticmethod
    def hash_password(password):
        return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
