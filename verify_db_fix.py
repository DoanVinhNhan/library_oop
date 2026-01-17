from app import create_app, db
from app.models.hold import Hold
from app.models.account_transaction import AccountTransaction
from sqlalchemy import inspect

app = create_app()

with app.app_context():
    inspector = inspect(db.engine)
    tables = inspector.get_table_names()
    print(f"Tables found: {tables}")
    
    if 'holds' in tables:
        print("SUCCESS: 'holds' table exists.")
    else:
        print("FAILURE: 'holds' table missing.")
        
    if 'account_transactions' in tables:
        print("SUCCESS: 'account_transactions' table exists.")
    else:
        print("FAILURE: 'account_transactions' table missing.")

    # Check Key Constraints via SQLAlchemy logic by trying to query
    try:
        # Just valid query compilation check
        db.session.query(AccountTransaction).all()
        print("SUCCESS: AccountTransaction query compiled (Mapper initialized).")
    except Exception as e:
        print(f"FAILURE: AccountTransaction Error: {e}")
