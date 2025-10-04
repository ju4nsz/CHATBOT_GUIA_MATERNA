"""add correo to usuarios

Revision ID: fd604cf4e21c
Revises: 3c9500952106
Create Date: 2025-10-04 16:22:36.313625

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'fd604cf4e21c'
down_revision: Union[str, Sequence[str], None] = '3c9500952106'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
