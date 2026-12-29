"""Add password hashes without changing legacy users/tasks."""
from alembic import op
import sqlalchemy as sa
revision = "002_auth"
down_revision = "001_stage14"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("users", sa.Column("password_hash", sa.Text(), nullable=True))
    op.create_check_constraint("users_password_hash_check", "users",
                               "password_hash IS NULL OR password_hash LIKE '$argon2id$%'")


def downgrade():
    raise RuntimeError("Миграция не удаляет пароли и не отключает защиту через downgrade")
