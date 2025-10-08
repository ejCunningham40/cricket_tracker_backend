"""Change value column from String to Integer

Revision ID: 8ad99ac59245
Revises: 
Create Date: 2025-10-07 14:47:31.964636

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '8ad99ac59245'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    # First, convert all 'value' strings to integers (if possible)
    connection = op.get_bind()
    connection.execute(sa.text("""
        UPDATE items
        SET value = CAST(value AS INTEGER)
        WHERE value GLOB '[0-9]*'
    """))

    # Then alter the column type
    op.alter_column('items', 'value',
               existing_type=sa.String(),
               type_=sa.Integer(),
               existing_nullable=True)


def downgrade():
    op.alter_column('items', 'value',
               existing_type=sa.Integer(),
               type_=sa.String(),
               existing_nullable=True)
