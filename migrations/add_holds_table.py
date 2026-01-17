"""
Database Migration: Add Holds Table
Run: flask db migrate -m "Add holds table"
Then: flask db upgrade
"""

from alembic import op
import sqlalchemy as sa
from datetime import datetime

def upgrade():
    # Create holds table
    op.create_table('holds',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('biblio_id', sa.Integer(), nullable=False),
        sa.Column('member_id', sa.Integer(), nullable=False),
        sa.Column('request_date', sa.DateTime(), nullable=False, default=datetime.utcnow),
        sa.Column('queue_position', sa.Integer(), nullable=False),
        sa.Column('status', sa.String(length=20), nullable=False),
        sa.Column('ready_date', sa.DateTime(), nullable=True),
        sa.Column('expiry_date', sa.DateTime(), nullable=True),
        sa.Column('notification_sent', sa.Boolean(), default=False),
        sa.Column('completed_date', sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(['biblio_id'], ['biblio.id'], ),
        sa.ForeignKeyConstraint(['member_id'], ['user.id'], ),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create indexes for better query performance
    op.create_index('idx_holds_biblio_status', 'holds', ['biblio_id', 'status'])
    op.create_index('idx_holds_member_status', 'holds', ['member_id', 'status'])
    op.create_index('idx_holds_queue', 'holds', ['biblio_id', 'queue_position'])

def downgrade():
    op.drop_index('idx_holds_queue')
    op.drop_index('idx_holds_member_status')
    op.drop_index('idx_holds_biblio_status')
    op.drop_table('holds')
