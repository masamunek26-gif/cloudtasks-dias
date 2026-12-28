from datetime import date, datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

class TaskInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    title: str = Field(min_length=1, max_length=120)
    description: str = Field(default="", max_length=2000)
    status: Literal["new", "in_progress", "done"] = "new"
    priority: Literal["low", "normal", "high"] = "normal"
    due_date: date | None = None

class TaskOut(TaskInput):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid", from_attributes=True)
    id: int = Field(gt=0)
    owner_id: int = Field(gt=0)
    created_at: datetime
    updated_at: datetime
