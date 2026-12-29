from datetime import datetime
from sqlalchemy import CheckConstraint, DateTime, Identity, Integer, Text, text
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint(r"char_length(btrim(name, E' \t\n\r')) BETWEEN 1 AND 120", name="users_name_check"),
        CheckConstraint("email = lower(btrim(email)) AND position('@' IN email) > 1", name="users_email_check"),
        CheckConstraint("role IN ('user', 'admin')", name="users_role_check"),
    )
    id: Mapped[int] = mapped_column(Integer, Identity(always=True), primary_key=True)
    name: Mapped[str] = mapped_column(Text)
    email: Mapped[str] = mapped_column(Text, unique=True)
    role: Mapped[str] = mapped_column(Text, server_default=text("'user'"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=text("CURRENT_TIMESTAMP"))
    password_hash: Mapped[str | None] = mapped_column(Text, nullable=True)
