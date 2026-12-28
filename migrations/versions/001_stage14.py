"""Baseline: existing stage-14 tables, no demo data."""
from alembic import op
revision = "001_stage14"
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    op.execute(r'''CREATE TABLE users (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    role TEXT NOT NULL DEFAULT 'user',
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT users_name_check CHECK (char_length(btrim(name, E' \t\n\r')) BETWEEN 1 AND 120),
    CONSTRAINT users_email_check CHECK (email = lower(btrim(email)) AND position('@' IN email) > 1),
    CONSTRAINT users_role_check CHECK (role IN ('user', 'admin'))
);
CREATE TABLE tasks (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    title TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'new',
    priority TEXT NOT NULL DEFAULT 'normal',
    due_date DATE,
    owner_id INTEGER NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT tasks_title_check CHECK (char_length(btrim(title, E' \t\n\r')) BETWEEN 1 AND 120
        AND title = btrim(title, E' \t\n\r')),
    CONSTRAINT tasks_description_check CHECK (char_length(description) <= 2000),
    CONSTRAINT tasks_status_check CHECK (status IN ('new', 'in_progress', 'done')),
    CONSTRAINT tasks_priority_check CHECK (priority IN ('low', 'normal', 'high')),
    CONSTRAINT tasks_owner_fk FOREIGN KEY (owner_id) REFERENCES users(id) ON DELETE RESTRICT
);''')

def downgrade():
    raise RuntimeError("Учебный baseline не удаляет таблицы с данными")
