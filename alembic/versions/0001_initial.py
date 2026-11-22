"""Create only the original Phase 3 tables.

Revision ID: 0001_initial
Revises:

Migration contents are frozen so adding future SQLAlchemy models does not
silently create newer tables in the initial migration.
"""
from alembic import op
from app.database import Base
from app import models  # noqa: F401

revision = '0001_initial'
down_revision = None
branch_labels = None
depends_on = None

ORIGINAL_TABLES = (
    'users', 'patients', 'patient_assignments',
    'vital_signs', 'activity_data', 'audit_events',
)

def original_table_objects():
    # SQLAlchemy sorts foreign-key dependencies when using tables=.
    return [Base.metadata.tables[name] for name in ORIGINAL_TABLES]

def upgrade():
    Base.metadata.create_all(bind=op.get_bind(), tables=original_table_objects())

def downgrade():
    Base.metadata.drop_all(bind=op.get_bind(), tables=original_table_objects())
