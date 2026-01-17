from flask import Flask
from app.config import config
from app.models import db
from app.infrastructure.configuration_manager import ConfigurationManager

def create_app(config_name='default'):
    # Templates and Static are one level up from app/
    app = Flask(__name__, 
                template_folder='../templates',
                static_folder='../static')
    
    # Load configuration via Singleton Manager
    config_manager = ConfigurationManager()
    config_manager.load_config(config_name)
    
    # Apply to Flask app
    app.config.from_object(config[config_name])
    
    # Initialize Extensions
    db.init_app(app)
    
    # Register Blueprints
    from app.controllers.auth import auth_bp
    from app.controllers.member import member_bp
    from app.controllers.catalog import catalog_bp
    from app.controllers.circulation import circulation_bp
    from app.controllers.admin import admin_bp
    from app.controllers.config import config_bp
    from app.controllers.ui_controller import ui_bp
    from app.controllers.user_controller import user_bp
    from app.controllers.report_controller import report_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(member_bp)
    app.register_blueprint(catalog_bp)
    app.register_blueprint(circulation_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(config_bp)
    app.register_blueprint(ui_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(report_bp)
    
    
    # Global User Loading
    from flask import request, g
    from app.infrastructure.session_manager import SessionManager
    from app.models.daos.user_dao import AccountDAO
    
    # Initialize managers inside app context if needed or use existing singletons
    session_manager = SessionManager()
    
    @app.before_request
    def load_user():
        session_id = request.cookies.get('session_id')
        g.user = None
        if session_id:
            session_data = session_manager.get_session(session_id)
            if session_data and 'user_id' in session_data:
                # Use DAO to fetch user
                dao = AccountDAO() # Create new instance or pull from app context
                g.user = dao.find_by_id(session_data['user_id'])
    
    @app.context_processor
    def inject_user():
        """Inject current_user into all templates"""
        return dict(current_user=g.user)
    
    @app.route('/')
    def index():
        return "Library Management System API is Running!"

    # Auto-migrate database (Add missing columns)
    with app.app_context():
        # Import all models to ensure they are registered with SQLAlchemy
        from app.models.user import User, Member, Librarian, Admin
        from app.models.catalog import Biblio, BookItem
        from app.models.circulation import Loan
        from app.models.hold import Hold
        from app.models.account_transaction import AccountTransaction
        
        # Create any missing tables (e.g. holds)
        db.create_all()
        
        try:
            check_and_migrate_db(app)
        except Exception as e:
            print(f"Migration Warning: {e}")

    return app

def check_and_migrate_db(app):
    """Ensure database schema has required columns"""
    import sqlite3
    import os
    
    uri = app.config.get('SQLALCHEMY_DATABASE_URI', '')
    if not uri.startswith('sqlite:///'):
        return
        
    db_path = uri.replace('sqlite:///', '')
    # Handle absolute/relative paths if necessary. 
    # For 'sqlite:///library_dev.db', it's relative to working dir (Source/) or instance folder?
    # Usually relative to instance folder if instance_relative_config=True (not set here).
    # Based on previous ls, it's in 'instance/library_dev.db' but config says just 'library_dev.db'.
    # Flask-SQLAlchemy with relative path usually means app_root/db_file. 
    # But earlier I found it in 'instance/'. Let's check both or trust standard behavior.
    
    # Actually, let's look for the file.
    real_path = db_path
    if not os.path.exists(real_path):
        # check instance folder
        instance_path = os.path.join(app.instance_path, db_path)
        if os.path.exists(instance_path):
            real_path = instance_path
        else:
            # Maybe it's just 'library_dev.db' in CWD
            if os.path.exists('instance/' + db_path):
                 real_path = 'instance/' + db_path

    if not os.path.exists(real_path):
        return

    conn = sqlite3.connect(real_path)
    cursor = conn.cursor()
    
    columns = [
        ('notify_overdue', 'BOOLEAN DEFAULT 1'),
        ('notify_hold_ready', 'BOOLEAN DEFAULT 1'),
        ('notify_due_soon', 'BOOLEAN DEFAULT 1')
    ]
    
    for col, typ in columns:
        try:
            cursor.execute(f"ALTER TABLE users ADD COLUMN {col} {typ}")
            print(f"[MIGRATION] Added column {col}")
        except Exception:
            pass # Column likely exists
            
    conn.commit()
    conn.close()
