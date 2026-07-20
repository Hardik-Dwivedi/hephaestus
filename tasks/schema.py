from pydantic import BaseModel, model_validator

from tasks.definition import TaskType, TaskPolicy

class TaskConfig(BaseModel):
    type: TaskType
    policy: TaskPolicy | None = None
