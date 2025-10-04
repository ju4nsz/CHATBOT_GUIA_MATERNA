"""add correo column to usuarios

Revision ID: 97f9bda90bbe
Revises: fd604cf4e21c
Create Date: 2025-10-04 16:36:51.086676

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '97f9bda90bbe'
down_revision: Union[str, Sequence[str], None] = 'fd604cf4e21c'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "usuarios",
        sa.Column("correo", sa.String(length=250), nullable=True)  # o False si quieres obligarlo
    )
    op.create_unique_constraint("uq_usuarios_correo", "usuarios", ["correo"])


def downgrade() -> None:
    op.drop_constraint("uq_usuarios_correo", "usuarios", type_="unique")
    op.drop_column("usuarios", "correo")
