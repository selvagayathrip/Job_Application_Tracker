
"""Add user roles

Revision ID: 6af7783f2713
Revises: 47430558e79e
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = '6af7783f2713'
down_revision = '47430558e79e'
branch_labels = None
depends_on = None


def upgrade():
    user_role = postgresql.ENUM(
        'USER',
        'ADMIN',
        name='user_role'
    )

    user_role.create(op.get_bind(), checkfirst=True)

    op.add_column(
        'users',
        sa.Column(
            'role',
            user_role,
            nullable=False,
            server_default='USER'
        )
    )


def downgrade():
    op.drop_column('users', 'role')

    user_role = postgresql.ENUM(
        'USER',
        'ADMIN',
        name='user_role'
    )

    user_role.drop(op.get_bind(), checkfirst=True)
