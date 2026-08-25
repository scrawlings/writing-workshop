"""initial empty schema

Revision ID: ad00aa2823ac
Revises: 
Create Date: 2026-08-25 15:29:29.942975

"""
from collections.abc import Sequence

# revision identifiers, used by Alembic.
revision: str = 'ad00aa2823ac'
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
