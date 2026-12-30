"""Add resume parsing fields

Revision ID: 1068edf90fec
Revises: 1894b488c989
Create Date: 2026-12-30 15:37:52.704292

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '1068edf90fec'
down_revision = '1894b488c989'
branch_labels = None
depends_on = None

def upgrade():
    with op.batch_alter_table('job_applications', schema=None) as batch_op:
        batch_op.add_column(sa.Column('resume_text', sa.Text(), nullable=True))
        batch_op.add_column(sa.Column('extracted_skills', sa.JSON(), nullable=True))


def downgrade():
    with op.batch_alter_table('job_applications', schema=None) as batch_op:
        batch_op.drop_column('extracted_skills')
        batch_op.drop_column('resume_text')


    # ### end Alembic commands ###
