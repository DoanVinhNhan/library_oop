import threading
import uuid

class SessionManager:
    """
    Singleton class to manage user sessions.
    In a real Flask app, `flask_login` or secure cookies handle this.
    However, for the purpose of the architecture requirement, we implement a
    manager that could track active sessions or store server-side session data.
    """
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls):
        if not cls._instance:
            with cls._lock:
                if not cls._instance:
                    cls._instance = super(SessionManager, cls).__new__(cls)
                    cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        
        self.session_file = 'sessions.json'
        self._active_sessions = self._load_sessions()
        self._initialized = True

    def _load_sessions(self):
        import json
        import os
        if os.path.exists(self.session_file):
            try:
                with open(self.session_file, 'r') as f:
                    return json.load(f)
            except:
                return {}
        return {}

    def _save_sessions(self):
        import json
        with open(self.session_file, 'w') as f:
            json.dump(self._active_sessions, f)

    def create_session(self, user_id, user_role):
        """Creates a new session for a user."""
        session_id = str(uuid.uuid4())
        self._active_sessions[session_id] = {
            'user_id': user_id,
            'role': user_role,
            'is_valid': True
        }
        self._save_sessions()
        return session_id

    def get_session(self, session_id):
        """Retrieves session details."""
        return self._active_sessions.get(session_id)

    def invalidate_session(self, session_id):
        """Invalidates a session (Logout)."""
        if session_id in self._active_sessions:
            del self._active_sessions[session_id]
            self._save_sessions()

    def is_active(self, session_id):
        return session_id in self._active_sessions
