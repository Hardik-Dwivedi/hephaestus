from pydantic import BaseModel, Field
from typing import Any

from workspace.task import TaskType

class ResponseSchema(BaseModel):
    objective: str
    task_type: TaskType 
    context: dict[str, Any] = Field(default_factory= dict)
    summary: str
