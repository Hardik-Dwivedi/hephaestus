from pydantic import BaseModel
from datetime import datetime

from tasks.task import Task

class PendingInteraction(BaseModel):

    id: str
    parent_task: Task
    details: str
    timestamp: datetime