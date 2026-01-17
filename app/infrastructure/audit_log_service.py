import logging
import os
from datetime import datetime

class AuditLogService:
    """
    Service to log critical system actions.
    Logs to a file (audit.log) and console.
    """
    def __init__(self, log_file='audit.log'):
        self.logger = logging.getLogger('audit_logger')
        self.logger.setLevel(logging.INFO)
        
        # File handler
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.INFO)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        
        # Formatter
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        if not self.logger.handlers:
            self.logger.addHandler(file_handler)
            self.logger.addHandler(console_handler)

    def log_action(self, action_type, user_id, details):
        """
        Logs a specific action.
        :param action_type: e.g., 'LOGIN', 'LOGOUT', 'CONFIG_CHANGE'
        :param user_id: ID of the user performing the action
        :param details: Description of the change
        """
        message = f"User: {user_id} | Action: {action_type} | Details: {details}"
        self.logger.info(message)
