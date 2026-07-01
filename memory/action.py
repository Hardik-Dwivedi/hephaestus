from typing import  Annotated 
from datetime import datetime
from uuid  import UUID

from memory.schema import ActionSchema
from workspace.task import TaskLog

class Action():

    def __init__(self, id: UUID,start_datetime: datetime,summary: str = "", task_logs: dict[str, TaskLog] = {},  end_datetime: datetime = None):
        self.id: UUID = id
        self.start_timestamp: Annotated[datetime,  "Datetime of command initialization"] = start_datetime
        self.end_timestamp: Annotated[datetime, "Datetime of command completion"] | None = end_datetime
        self.task_logs: dict[str, TaskLog] = task_logs
        self.summary: str = summary
    
    @classmethod
    def build_from_log(cls, log: ActionSchema):
        return Action(id = id, start_datetime= log.start_datetime, end_datetime= log.end_datetime, task_logs= log.task_logs, sumarry = log.summary)

    def addTask(self, task_log: TaskLog):
        if task_log.action_id == self.id:
            self.task_logs[task_log.id] = task_log

        raise KeyError("Task does not belong to the action.")
