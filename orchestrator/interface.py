from uuid import uuid4
from datetime import datetime

from orchestrator.pending_interactions import PendingInteraction
from tasks.task import TaskProposal, Task, TaskStatus
from nodes.agents.proposal_publisher import ProposalPublisher
from memory.memory import Memory

class Interface:
    def __init__(self, publisher, memory: Memory):
        self._pending_interactions : dict[str, PendingInteraction] = {}
        self._publisher:ProposalPublisher = publisher
        self._memory = memory

    def add(self, task: Task, details: str):
        interaction = PendingInteraction(
            id = uuid4().hex[:8],
            task_id= task.id,
            action_id= task.action_id,
            memory= task.memory,
            agent_id= task.agent_id,
            details = details,
            timestamp= datetime.now()
        )
        task.status = TaskStatus.PENDING
        self._pending_interactions[interaction.id] = interaction

    async def complete(self, id: str, response ):
        
        pending = self._pending_interactions[id]

        proposal = TaskProposal(
            action_id= pending.task.action_id,
            parent_task_id= pending.task.task_id,
            proposer_agent_id= pending.task.agent_id,
            objective= "Use this information to perform the task from memory.",
            context= [{
                "response": {response},
                "question": {pending.details} 
            }]
            memory= pending.task.memory
        )

        self._memory.log_task_completed(pending.parent_task)

        del pending

        await  self._publisher.publish(proposal)
        