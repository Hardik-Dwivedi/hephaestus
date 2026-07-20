import asyncio

from tasks.task import Task

class TaskQueue(asyncio.Queue[Task]):

    def __init__(self):
        super().__init__()

    async def enqueue(self, task):
        await self.put(task)

    async def dequeue(self):
        if(self.empty()):
            raise ValueError(f"Failed to deqeue: Queue is empty.")
        
        return await self.get()