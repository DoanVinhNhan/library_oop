"""
Audit Log DAO - Data access for audit logs
"""
from app.models.audit_log import AuditLog
from app import db
from datetime import datetime, timedelta

class AuditLogDAO:
    """Data access layer for audit logs"""
    
    def create_log(self, user_id, username, action, entity_type=None, entity_id=None, description=None, ip_address=None):
        """Create a new audit log entry"""
        log = AuditLog(
            user_id=user_id,
            username=username,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            description=description,
            ip_address=ip_address
        )
        
        db.session.add(log)
        db.session.commit()
        return log
    
    def get_logs(self, limit=100, offset=0, user_id=None, action=None, start_date=None, end_date=None):
        """Get audit logs with filters"""
        query = AuditLog.query
        
        if user_id:
            query = query.filter_by(user_id=user_id)
        
        if action:
            query = query.filter_by(action=action)
        
        if start_date:
            query = query.filter(AuditLog.created_at >= start_date)
        
        if end_date:
            query = query.filter(AuditLog.created_at <= end_date)
        
        return query.order_by(AuditLog.created_at.desc()).limit(limit).offset(offset).all()
    
    def get_recent_logs(self, limit=50):
        """Get most recent audit logs"""
        return AuditLog.query.order_by(AuditLog.created_at.desc()).limit(limit).all()
    
    def count_logs(self, user_id=None, action=None, start_date=None, end_date=None):
        """Count logs with filters"""
        query = AuditLog.query
        
        if user_id:
            query = query.filter_by(user_id=user_id)
        
        if action:
            query = query.filter_by(action=action)
        
        if start_date:
            query = query.filter(AuditLog.created_at >= start_date)
        
        if end_date:
            query = query.filter(AuditLog.created_at <= end_date)
        
        return query.count()
