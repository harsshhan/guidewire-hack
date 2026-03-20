"""Initial schema - all tables

Revision ID: 001_initial
Revises: None
Create Date: 2026-03-20
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = '001_initial'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    
    op.create_table('workers',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('phone', sa.String(length=15), nullable=False),
        sa.Column('city', sa.String(length=100), nullable=False),
        sa.Column('pincode', sa.String(length=10), nullable=False),
        sa.Column('platform', sa.String(length=50), nullable=False),
        sa.Column('avg_hours', sa.Float(), nullable=False),
        sa.Column('avg_earnings', sa.Float(), nullable=False),
        sa.Column('vehicle_type', sa.String(length=50), nullable=False),
        sa.Column('zone_risk_score', sa.Float(), nullable=True),
        sa.Column('firebase_uid', sa.String(length=255), nullable=True),
        sa.Column('upi_id', sa.String(length=255), nullable=True),
        sa.Column('language', sa.String(length=10), server_default='en'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('phone'),
        sa.UniqueConstraint('firebase_uid'),
    )
    op.create_index(op.f('ix_workers_id'), 'workers', ['id'])
    op.create_index(op.f('ix_workers_phone'), 'workers', ['phone'])
    op.create_index(op.f('ix_workers_pincode'), 'workers', ['pincode'])

    
    op.create_table('policies',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('worker_id', sa.Integer(), nullable=False),
        sa.Column('plan_type', sa.String(length=50), nullable=False),
        sa.Column('weekly_premium', sa.Float(), nullable=False),
        sa.Column('adjusted_premium', sa.Float(), nullable=False),
        sa.Column('max_payout', sa.Float(), nullable=False),
        sa.Column('status', sa.String(length=20), nullable=False, server_default='ACTIVE'),
        sa.Column('start_date', sa.DateTime(timezone=True), nullable=False),
        sa.Column('end_date', sa.DateTime(timezone=True), nullable=False),
        sa.Column('auto_renew', sa.Boolean(), server_default='true'),
        sa.Column('razorpay_order_id', sa.String(length=255), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.ForeignKeyConstraint(['worker_id'], ['workers.id']),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_policies_id'), 'policies', ['id'])
    op.create_index(op.f('ix_policies_worker_id'), 'policies', ['worker_id'])

    
    op.create_table('claims',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('worker_id', sa.Integer(), nullable=False),
        sa.Column('policy_id', sa.Integer(), nullable=False),
        sa.Column('disruption_type', sa.String(length=50), nullable=False),
        sa.Column('trigger_data', postgresql.JSONB(), nullable=True),
        sa.Column('disruption_hours', sa.Float(), nullable=False, server_default='0'),
        sa.Column('payout_amount', sa.Float(), nullable=False, server_default='0'),
        sa.Column('status', sa.String(length=20), nullable=False, server_default='PROCESSING'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.ForeignKeyConstraint(['policy_id'], ['policies.id']),
        sa.ForeignKeyConstraint(['worker_id'], ['workers.id']),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_claims_id'), 'claims', ['id'])
    op.create_index(op.f('ix_claims_worker_id'), 'claims', ['worker_id'])

    
    op.create_table('payouts',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('claim_id', sa.Integer(), nullable=False),
        sa.Column('worker_id', sa.Integer(), nullable=False),
        sa.Column('amount', sa.Float(), nullable=False),
        sa.Column('upi_id', sa.String(length=255), nullable=True),
        sa.Column('razorpay_payout_id', sa.String(length=255), nullable=True),
        sa.Column('status', sa.String(length=20), nullable=False, server_default='PENDING'),
        sa.Column('processed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.ForeignKeyConstraint(['claim_id'], ['claims.id']),
        sa.ForeignKeyConstraint(['worker_id'], ['workers.id']),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_payouts_id'), 'payouts', ['id'])
    op.create_index(op.f('ix_payouts_claim_id'), 'payouts', ['claim_id'])
    op.create_index(op.f('ix_payouts_worker_id'), 'payouts', ['worker_id'])

    
    op.create_table('disruption_logs',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('pincode', sa.String(length=10), nullable=False),
        sa.Column('disruption_type', sa.String(length=50), nullable=False),
        sa.Column('api_data', postgresql.JSONB(), nullable=True),
        sa.Column('threshold_breached', sa.Boolean(), server_default='false'),
        sa.Column('checked_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_disruption_logs_id'), 'disruption_logs', ['id'])
    op.create_index(op.f('ix_disruption_logs_pincode'), 'disruption_logs', ['pincode'])


def downgrade() -> None:
    op.drop_table('disruption_logs')
    op.drop_table('payouts')
    op.drop_table('claims')
    op.drop_table('policies')
    op.drop_table('workers')
