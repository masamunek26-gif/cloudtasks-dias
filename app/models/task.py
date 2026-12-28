from datetime import date, datetime
from sqlalchemy import CheckConstraint, Date, DateTime, ForeignKey, Identity, Integer, Text, text
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base


class Task(Base):
    __tablename__ = "tasks"
    __table_args__ = (
        CheckConstraint(r"char_length(btrim(title, E' \t\n\r')) BETWEEN 1 AND 120 AND title = btrim(title, E' \t\n\r')", name="tasks_title_check"),
        CheckConstraint("char_length(description) <= 2000", name="tasks_description_check"),
        CheckConstraint("status IN ('new', 'in_progress', 'done')", name="tasks_status_check"),
        CheckConstraint("priority IN ('low', 'normal', 'high')", name="tasks_priority_check"),
    )
    id: Mapped[int] = mapped_column(Integer, Identity(always=True), primary_key=True)
    title: Mapped[str] = mapped_column(Text)
    description: Mapped[str] = mapped_column(Text, server_default=text("''"))
    status: Mapped[str] = mapped_column(Text, server_default=text("'new'"))
    priority: Mapped[str] = mapped_column(Text, server_default=text("'normal'"))
    due_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    owner_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", name="tasks_owner_fk", ondelete="RESTRICT"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=text("CURRENT_TIMESTAMP"))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=text("CURRENT_TIMESTAMP"))
