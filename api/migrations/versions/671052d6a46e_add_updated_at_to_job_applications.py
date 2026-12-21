"""add updated_at to job applications"""

from alembic import op
import sqlalchemy as sa

revision = '671052d6a46e'
down_revision = '8fed2d4bccff'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        'job_applications',
        sa.Column('updated_at', sa.DateTime(), nullable=True)
    )

    op.execute(
        "UPDATE job_applications "
        "SET updated_at = CURRENT_TIMESTAMP "
        "WHERE updated_at IS NULL"
    )

    op.alter_column(
        'job_applications',
        'updated_at',
        existing_type=sa.DateTime(),
        nullable=False
    )


def downgrade():
    op.drop_column('job_applications', 'updated_at')