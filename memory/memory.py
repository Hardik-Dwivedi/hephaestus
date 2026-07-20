from datetime import datetime

from memory.action import Action
from memory.schema import ActionSchema
from tasks.task import Task, TaskStatus


class Memory:
    def __init__(self, action_logs = dict()):

        self.action_logs: dict[str, Action] = action_logs

    def restore(self, logs: dict[str, ActionSchema]):
        action_logs = {}
        for action_id in logs:
            action_logs[action_id] = Action.build_from_log(logs[action_id])

        self.action_logs = action_logs

    def add_action(self, action: Action):
        action_id = str(action.id)
        self.action_logs[action_id] = action
        return action_id

    def get_action(self, action_id: str):
        return self.action_logs[str(action_id)]

    def log_task_running(self, task: Task):
        action = self.get_action(task.action_id)

        task.status = TaskStatus.RUNNING
        action.append_log(task.generateLog())

    def log_task_completed(
        self,
        task: Task,
        summary: str,
    ):
        action = self.get_action(task.action_id)

        task.status = TaskStatus.COMPLETED

        log = task.generateLog()
        log.summary = summary

        action.append_log(log)

    def log_task_failed(
        self,
        task: Task,
        error: str = "",
    ):
        action = self.get_action(task.action_id)

        task.status = TaskStatus.FAILED

        log = task.generateLog()
        log.summary = error

        action.append_log(log)

    def complete_action(
        self,
        action_id: str,
        summary: str = "",
    ):
        action = self.get_action(action_id)

        action.summary = summary
        action.complete()

    def generate_log(self):
        return {action_id: log.generate_log().model_dump() for action_id, log in self.action_logs.items()}