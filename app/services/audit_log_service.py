"""
Audit Log Service - Business logic for audit logging
"""
from app.models.daos.audit_log_dao import AuditLogDAO
from flask import request, g

class AuditLogService:
    """Service for audit logging"""
    
    def __init__(self):
        self.dao = AuditLogDAO()
    
    def log_action(self, action, entity_type=None, entity_id=None, description=None):
        """
        Log an action
        
        Args:
            action: Action name (e.g., 'LOGIN', 'CHECKOUT', 'WAIVE_FINE')
            entity_type: Type of entity affected (e.g., 'Loan', 'Member')
            entity_id: ID of entity affected
            description: Additional description
        """
        # Get user info from Flask g object
        user_id = g.user.id if hasattr(g, 'user') and g.user else None
        username = g.user.username if hasattr(g, 'user') and g.user else 'System'
        
        # Get IP address
        ip_address = request.remote_addr if request else None
        
        return self.dao.create_log(
            user_id=user_id,
            username=username,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            description=description,
            ip_address=ip_address
        )
    
    def get_logs(self, limit=100, offset=0, **filters):
        """Get audit logs with filters"""
        return self.dao.get_logs(limit, offset, **filters)
    
    def get_recent_logs(self, limit=50):
        """Get recent audit logs"""
        return self.dao.get_recent_logs(limit)
