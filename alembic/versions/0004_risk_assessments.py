"""Create or adopt the risk assessment table without losing demo records.

Revision ID: 0004_risk_assessments
Revises: 0002_activity_lookup

Some early installations inadvertently created the risk table during the
initial metadata.create_all migration. Confirm its shape and preserve it
instead of attempting a duplicate CREATE TABLE.
"""
from alembic import op
import sqlalchemy as sa

revision = '0004_risk_assessments'
down_revision = '0002_activity_lookup'
branch_labels = None
depends_on = None

TABLE = 'risk_assessments'
INDEX = 'ix_risk_patient_created'
EXPECTED_COLUMNS = {
    'id', 'patient_id', 'source_vital_id', 'created_at', 'score',
    'level', 'rules_version', 'result_json',
}


def upgrade():
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    if TABLE not in inspector.get_table_names():
        op.create_table(
            TABLE,
            sa.Column('id', sa.Integer(), primary_key=True),
            sa.Column('patient_id', sa.Integer(),
                      sa.ForeignKey('patients.id', ondelete='CASCADE'), nullable=False),
            sa.Column('source_vital_id', sa.Integer(),
                      sa.ForeignKey('vital_signs.id', ondelete='SET NULL')),
            sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
            sa.Column('score', sa.Integer()),
            sa.Column('level', sa.String(32), nullable=False),
            sa.Column('rules_version', sa.String(32), nullable=False),
            sa.Column('result_json', sa.Text(), nullable=False),
        )
        inspector = sa.inspect(bind)
    else:
        actual_columns = {col['name'] for col in inspector.get_columns(TABLE)}
        if not EXPECTED_COLUMNS.issubset(actual_columns):
            raise RuntimeError(
                'Existing risk_assessments table has an unexpected schema. '
                'Back up the database and inspect its columns before migrating. '
                f'Missing columns: {sorted(EXPECTED_COLUMNS - actual_columns)}'
            )

    index_names = {idx['name'] for idx in inspector.get_indexes(TABLE)}
    if INDEX not in index_names:
        op.create_index(INDEX, TABLE, ['patient_id', 'created_at'])


def downgrade():
    op.drop_index(INDEX, table_name=TABLE)
    op.drop_table(TABLE)
