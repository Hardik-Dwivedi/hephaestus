from models.response_schema import ResponseSchema
from models.model import BaseModelProvider
from orchestrator.message_queue import TaskQueue 
from agents.proposal_publisher import ProposalPublisher
from tools.schema import ToolDescription
from workspace.task import Task, TaskProposal

class Agent:
    def __init__(self, id: str, role: str, model: BaseModelProvider , tool_descriptions: dict[str, ToolDescription], publisher: ProposalPublisher):
        self._id = id
        self._role = role
        self._model = model
        self._tool_descriptions: dict[str, ToolDescription] = tool_descriptions
        self._publisher = publisher

        self._running = False
        self._task_queue = TaskQueue()

    async def add_task(self, task: Task):
        await self._task_queue.push(task)

    async def perform(self, task: Task) -> TaskProposal:
        prompt = """"""

        try:
            response: ResponseSchema = await self.model.generate(prompt)

            task_proposal: TaskProposal.model_validate({
                "parent_task_id": f"{task.id}",
                "objective": response.objective,
                "context": response.context,
                "memory": response.summary ,
                "task_type": response.task_type
            })

            return task_proposal 
        
        except Exception as e:
            print(str(e))
            raise
