
"""sync models with database

Revision ID: db3afe57934a
Revises: 5ca4fdb1d493
"""

from alembic import op
import sqlalchemy as sa

revision = 'db3afe57934a'
down_revision = '5ca4fdb1d493'
branch_labels = None
depends_on = None


def upgrade():
    # Add daily protein goal safely for existing users.
    op.add_column(
        'users',
        sa.Column(
            'daily_protein_goal',
            sa.Float(),
            nullable=False,
            server_default='150.0'
        )
    )

    # Preserve email uniqueness.
    # PostgreSQL already has users_email_key, so no replacement
    # index is needed.


def downgrade():
    op.drop_column('users', 'daily_protein_goal')
