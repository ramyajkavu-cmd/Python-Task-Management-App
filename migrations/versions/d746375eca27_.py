
"""Create initial Task and TaskActivity tables."""

from alembic import op
import sqlalchemy as sa

# revision identifiers
revision = 'd746375eca27'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'task',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('title', sa.String(length=200), nullable=False),
        sa.Column('description', sa.String(length=500)),
        sa.Column('priority', sa.String(length=20)),
        sa.Column('category', sa.String(length=50)),
        sa.Column('status', sa.String(length=20)),
        sa.Column('due_date', sa.Date()),
        sa.Column('created_date', sa.DateTime()),
        sa.Column('updated_date', sa.DateTime())
    )

    op.create_table(
        'task_activity',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('task_id', sa.Integer(), nullable=True),
        sa.Column('task_title', sa.String(length=200)),
        sa.Column('action', sa.String(length=50)),
        sa.Column('details', sa.String(length=500)),
        sa.Column('activity_date', sa.DateTime())
    )


def downgrade():
    op.drop_table('task_activity')
    op.drop_table('task')
