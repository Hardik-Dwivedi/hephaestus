from pydantic import BaseModel
from datetime import datetime
from workspace.task import TaskLog

class ActionSchema(BaseModel):
    id: str
    start_time: datetime
    end_time: datetime | None
    task_logs: dict[str, TaskLog]
    summary: str
