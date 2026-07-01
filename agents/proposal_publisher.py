from ..workspace.task import TaskProposal
from ..orchestrator.message_queue import ProposalQueue


class ProposalPublisher:

    def __init__(self, queue: ProposalQueue):

        self._queue = queue

    async def publish(self, proposal: TaskProposal):
        await self._queue.push(proposal)
