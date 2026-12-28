from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class TaskInput(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    title: str = Field(min_length=1, max_length=120)
    description: str = Field(default="", max_length=2000)
    status: Literal["new", "in_progress", "done"] = "new"
    priority: Literal["low", "normal", "high"] = "normal"


class TaskOut(TaskInput):
    id: int = Field(gt=0)