from typing import Annotated
from datetime import datetime
from uuid import UUID

from memory.schema import ActionSchema
from tasks.task import TaskLog


class Action():

    def __init__(
        self,
        id: UUID,
        start_datetime: datetime,
        summary: str = "",
        task_logs: dict[str, TaskLog] | None = None,
        end_datetime: datetime | None = None,
    ):
        self.id: UUID = id
        self.start_timestamp: Annotated[datetime, "Datetime of command initialization"] = start_datetime
        self.end_timestamp: Annotated[datetime, "Datetime of command completion"] | None = end_datetime
        self.task_logs: dict[str, TaskLog] = task_logs or {}
        self.summary: str = summary

    @classmethod
    def build_from_log(cls, log: ActionSchema):
        return cls(
            id=UUID(log.id),
            start_datetime=log.start_time,
            end_datetime=log.end_time,
            task_logs=log.task_logs,
            summary=log.summary,
        )

    def append_log(self, task_log: TaskLog):
        if task_log.action_id != str(self.id):
            raise KeyError("Task does not belong to the action.")

        self.task_logs[task_log.id] = task_log

    def complete(self):
        self.end_timestamp = datetime.now()

    def num_tasks(self) -> int:
        return len(self.task_logs)

    def generate_log(self):
        return ActionSchema(
            id=self.id,
            start_time = self.start_timestamp,
            end_time= self.end_timestamp,
            task_logs= self.task_logs,
            summary= self.summary
        )
