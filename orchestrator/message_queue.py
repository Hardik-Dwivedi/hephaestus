import asyncio
from typing import Generic, TypeVar
from ..workspace.task import TaskProposal

T = TypeVar("T")

class MessageQueue(Generic[T]):

    def __init__(self):
        self._queue: asyncio.Queue[TaskProposal] = asyncio.Queue()

    async def push(self, proposal: TaskProposal):
        await self._queue.put(proposal)

    async def pop(self) -> TaskProposal:
        return await self._queue.get()


class TaskQueue(MessageQueue[Task]):
    pass

class ProposalQueue(MessageQueue[TaskProposal]):
    pass
