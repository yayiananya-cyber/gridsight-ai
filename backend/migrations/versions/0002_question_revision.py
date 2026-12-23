"""Track regenerated task sets."""
from alembic import op
import sqlalchemy as sa
revision="0002"
down_revision="0001"
branch_labels=None
depends_on=None

def upgrade():
    op.add_column("challenges",sa.Column("question_revision",sa.Integer(),nullable=False,server_default="0"))

def downgrade():
    op.drop_column("challenges","question_revision")
