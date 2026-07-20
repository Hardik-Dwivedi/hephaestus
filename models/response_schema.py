from pydantic import BaseModel, Field
from typing import Any

from tasks.task import TaskType
from tools.schema import ToolProposalFromModel

class ResponseSchema(BaseModel):
    objective: str
    task_type: TaskType 
    tool: ToolProposalFromModel | None = None
    context: str
    summary: str
