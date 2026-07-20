import asyncio
from tasks.task import Task, TaskProposal
from typing import Generic, TypeVar

T = TypeVar("T")

class MessageQueue(Generic[T]):

    def __init__(self):
        self._queue: asyncio.Queue[T] = asyncio.Queue()

    async def push(self, item: T):
        await self._queue.put(item)

    async def pop(self) -> T:
        return await self._queue.get()

    def snapshot(self) -> list[T]:
        return list(self._queue._queue)

    def restore(self, items: list[T]) -> None:
        self._queue = asyncio.Queue()
        for item in items:
            self._queue.put_nowait(item)

class TaskQueue(MessageQueue[Task]):
    pass

class ProposalQueue(MessageQueue[TaskProposal]):
    pass
