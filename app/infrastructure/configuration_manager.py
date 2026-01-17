import threading
from app.config import config

class ConfigurationManager:
    """
    Singleton class to manage global application configuration.
    Ensures that configuration is loaded once and accessed consistently.
    """
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            with cls._lock:
                # Double-checked locking
                if not cls._instance:
                    cls._instance = super(ConfigurationManager, cls).__new__(cls)
                    cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        
        self._config_data = {}
        self._current_env = 'default'
        self._initialized = True
    
    def load_config(self, env_name='default'):
        """Loads the configuration for the specified environment."""
        self._current_env = env_name
        # In a real scenario, this might load from a DB or YAML file
        # Here we wrap the object-based config for consistent access
        config_obj = config.get(env_name, config['default'])
        
        # Flattening config object to dictionary for easier access if needed, 
        # or we could just store the object.
        for key in dir(config_obj):
            if key.isupper():
                self._config_data[key] = getattr(config_obj, key)
        
        print(f"Configuration loaded for environment: {env_name}")

    def get_setting(self, key, default=None):
        """Retrieves a specific configuration setting."""
        return self._config_data.get(key, default)

    def get_all_settings(self):
        """Returns all configuration settings."""
        return self._config_data.copy()

    def set_setting(self, key, value):
        """Updates a configuration setting."""
        # In real app, persist to DB here
        self._config_data[key] = value

    def reload_config(self):
        """Reloads the configuration (e.g., if changed in DB)."""
        # Placeholder for dynamic reload logic
        self.load_config(self._current_env)
