"""
Database Migration: Add Notification Preferences
Run: flask db migrate -m "Add notification preferences"
Then: flask db upgrade
"""

from alembic import op
import sqlalchemy as sa

def upgrade():
    # Add columns to users table (since generic User model uses Single Table Inheritance)
    op.add_column('users', sa.Column('notify_overdue', sa.Boolean(), server_default='1', nullable=True))
    op.add_column('users', sa.Column('notify_hold_ready', sa.Boolean(), server_default='1', nullable=True))
    op.add_column('users', sa.Column('notify_due_soon', sa.Boolean(), server_default='1', nullable=True))

def downgrade():
    with op.batch_alter_table('users') as batch_op:
        batch_op.drop_column('notify_due_soon')
        batch_op.drop_column('notify_hold_ready')
        batch_op.drop_column('notify_overdue')
