from typing import  Annotated 
from datetime import datetime
from uuid  import UUID

from ..agents.task import TaskLog

class Action():

    def __init__(self, id: UUID,start_datetime: datetime, root_task_log: TaskLog, summary: str):
        self.id: UUID = id
        self.start_timestamp: Annotated[datetime,  "Datetime of command initialization"] = start_datetime
        self.end_timestamp: Annotated[datetime, "Datetime of command completion"] | None = None
        self.task_logs: dict[str, TaskLog] = {root_task.id: root_task_log}
        self.summary: str = ""

    def addTask(self, task_log: TaskLog):
        if task_log.action_id == self.id:
            self.task_logs[task_log.id] = task_log

        raise KeyError("Task does not belong to the action.")
