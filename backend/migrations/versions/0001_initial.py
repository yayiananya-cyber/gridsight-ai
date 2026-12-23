"""Initial benchmark schema."""
from alembic import op
import sqlalchemy as sa
revision="0001"
down_revision=None
branch_labels=None
depends_on=None

def upgrade():
    op.create_table("generated_images",sa.Column("id",sa.String(),primary_key=True),sa.Column("png",sa.String(),nullable=False),sa.Column("svg",sa.String(),nullable=False),sa.Column("seed",sa.Integer(),nullable=False),sa.Column("difficulty",sa.String(),nullable=False),sa.Column("created_at",sa.DateTime(timezone=True)))
    op.create_table("scene_metadata",sa.Column("image_id",sa.String(),sa.ForeignKey("generated_images.id",ondelete="CASCADE"),primary_key=True),sa.Column("data",sa.JSON(),nullable=False))
    op.create_table("challenges",sa.Column("id",sa.String(),primary_key=True),sa.Column("image_id",sa.String(),sa.ForeignKey("generated_images.id",ondelete="CASCADE"),unique=True,nullable=False),sa.Column("saved",sa.Boolean()),sa.Column("created_at",sa.DateTime(timezone=True)))
    op.create_table("questions",sa.Column("id",sa.String(),primary_key=True),sa.Column("challenge_id",sa.String(),sa.ForeignKey("challenges.id",ondelete="CASCADE"),nullable=False),sa.Column("text",sa.Text(),nullable=False),sa.Column("category",sa.String(),nullable=False),sa.Column("difficulty",sa.String(),nullable=False),sa.Column("format",sa.String(),nullable=False),sa.Column("spec",sa.JSON(),nullable=False))
    op.create_table("ground_truth_answers",sa.Column("question_id",sa.String(),sa.ForeignKey("questions.id",ondelete="CASCADE"),primary_key=True),sa.Column("answer",sa.JSON(),nullable=False),sa.Column("method",sa.String(),nullable=False))
    op.create_table("ai_models",sa.Column("id",sa.String(),primary_key=True),sa.Column("provider",sa.String(),nullable=False),sa.Column("name",sa.String(),nullable=False),sa.Column("is_mock",sa.Boolean(),nullable=False))
    op.create_table("evaluation_runs",sa.Column("id",sa.String(),primary_key=True),sa.Column("model_id",sa.String(),sa.ForeignKey("ai_models.id"),nullable=False),sa.Column("status",sa.String(),nullable=False),sa.Column("created_at",sa.DateTime(timezone=True)))
    op.create_table("evaluation_results",sa.Column("id",sa.String(),primary_key=True),sa.Column("run_id",sa.String(),sa.ForeignKey("evaluation_runs.id",ondelete="CASCADE"),nullable=False),sa.Column("question_id",sa.String(),sa.ForeignKey("questions.id",ondelete="SET NULL")),sa.Column("question_text",sa.Text(),nullable=False),sa.Column("category",sa.String(),nullable=False),sa.Column("difficulty",sa.String(),nullable=False),sa.Column("expected",sa.JSON(),nullable=False),sa.Column("response",sa.JSON()),sa.Column("correct",sa.Boolean(),nullable=False),sa.Column("status",sa.String(),nullable=False),sa.Column("latency_ms",sa.Float(),nullable=False),sa.Column("usage",sa.JSON()),sa.Column("error",sa.Text()))
    op.create_table("benchmark_reports",sa.Column("id",sa.String(),primary_key=True),sa.Column("created_at",sa.DateTime(timezone=True)),sa.Column("format",sa.String(),nullable=False),sa.Column("filters",sa.JSON(),nullable=False),sa.Column("snapshot",sa.JSON(),nullable=False))

def downgrade():
    for name in ("benchmark_reports","evaluation_results","evaluation_runs","ai_models","ground_truth_answers","questions","challenges","scene_metadata","generated_images"):
        op.drop_table(name)

