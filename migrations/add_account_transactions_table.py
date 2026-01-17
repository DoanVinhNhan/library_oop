"""
Database Migration: Add Account Transactions Table
Run: flask db migrate -m "Add account transactions table"
Then: flask db upgrade
"""

from alembic import op
import sqlalchemy as sa
from datetime import datetime

def upgrade():
    # Create account_transactions table
    op.create_table('account_transactions',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('member_id', sa.Integer(), nullable=False),
        sa.Column('transaction_type', sa.String(length=20), nullable=False),
        sa.Column('amount', sa.Float(), nullable=False),
        sa.Column('loan_id', sa.Integer(), nullable=True),
        sa.Column('reason', sa.String(length=500), nullable=True),
        sa.Column('waived_by', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, default=datetime.utcnow),
        sa.ForeignKeyConstraint(['member_id'], ['user.id'], ),
        sa.ForeignKeyConstraint(['loan_id'], ['loan.id'], ),
        sa.ForeignKeyConstraint(['waived_by'], ['user.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create indexes for better query performance
    op.create_index('idx_transactions_member', 'account_transactions', ['member_id'])
    op.create_index('idx_transactions_type', 'account_transactions', ['transaction_type'])
    op.create_index('idx_transactions_date', 'account_transactions', ['created_at'])

def downgrade():
    op.drop_index('idx_transactions_date')
    op.drop_index('idx_transactions_type')
    op.drop_index('idx_transactions_member')
    op.drop_table('account_transactions')
