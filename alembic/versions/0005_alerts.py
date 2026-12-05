"""Add persistent alert records."""
from alembic import op
import sqlalchemy as sa
revision = "0005_alerts"
down_revision = "0004_risk_assessments"
branch_labels = None
depends_on = None

def upgrade():
    if "alerts" not in sa.inspect(op.get_bind()).get_table_names():
        op.create_table("alerts",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("patient_id", sa.Integer(), sa.ForeignKey("patients.id", ondelete="CASCADE"), nullable=False),
            sa.Column("vital_id", sa.Integer(), sa.ForeignKey("vital_signs.id", ondelete="SET NULL")),
            sa.Column("severity", sa.String(20), nullable=False),
            sa.Column("status", sa.String(20), nullable=False),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
            sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
            sa.UniqueConstraint("vital_id", name="uq_alert_vital"))
def downgrade():
    op.drop_table("alerts")
