from abc import ABC, abstractmethod
from enum import Enum
from pydantic import BaseModel

from workers.task_queue import TaskQueue
from tasks.task import Task

class WorkerStatus(str, Enum):
    READY = "READY"
    STOPPED = "STOPPED"
    RUNNING = "RUNNING"

class WorkerId(BaseModel):
    id: str

class Worker(ABC):

    @abstractmethod
    def __init__(self, id: WorkerStatus):
        self.id: WorkerId = id
        self._task_queue: TaskQueue = TaskQueue()
        self._status: WorkerStatus = WorkerStatus.STOPPED

    @abstractmethod
    async def run(self):
        self._status = WorkerStatus.RUNNING
        pass

    @abstractmethod
    async def stop(self):
        self._status = WorkerStatus.STOPPED
        pass    

    async def add_task(self, task: Task):
        await self._task_queue.enqueue(task)

    @abstractmethod
    @classmethod
    def build_from_spec(cls):
        pass