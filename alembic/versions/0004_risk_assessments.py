"""Persist append-only risk scoring snapshots.

Revision ID: 0004_risk_assessments
Revises: 0002_activity_lookup (current main branch)
NOTE: the separate alert-system feature branch has an alternate migration
head. If that feature is merged before this change, reconcile Alembic
branches and update down_revision; never apply competing heads blindly.
"""
from alembic import op
import sqlalchemy as sa
revision='0004_risk_assessments'
down_revision='0002_activity_lookup'
branch_labels=None
depends_on=None

def upgrade():
    op.create_table('risk_assessments',
        sa.Column('id',sa.Integer(),primary_key=True),
        sa.Column('patient_id',sa.Integer(),sa.ForeignKey('patients.id',ondelete='CASCADE'),nullable=False),
        sa.Column('source_vital_id',sa.Integer(),sa.ForeignKey('vital_signs.id',ondelete='SET NULL')),
        sa.Column('created_at',sa.DateTime(timezone=True),nullable=False),
        sa.Column('score',sa.Integer()),
        sa.Column('level',sa.String(32),nullable=False),
        sa.Column('rules_version',sa.String(32),nullable=False),
        sa.Column('result_json',sa.Text(),nullable=False))
    op.create_index('ix_risk_patient_created','risk_assessments',['patient_id','created_at'])

def downgrade():
    op.drop_index('ix_risk_patient_created',table_name='risk_assessments')
    op.drop_table('risk_assessments')
