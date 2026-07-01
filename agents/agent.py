from ..models.schema import ResponseSchema
from .schemas import TaskProposal, Task, AgentConfig
from ..models.model import BaseModelProvider
from ..models.model_factory import ModelFactory
from ..orchestrator.message_queue import TaskQueue 
from .proposal_publisher import ProposalPublisher

class Agent:
    def __init__(self, id: str, role: str, model: BaseModelProvider , tools, publisher: ProposalPublisher):
        self._id = id
        self._role = role
        self._model = model
        self._tools_list = tools
        self._publisher = publisher

        self._running = False
        self._task_queue = TaskQueue()

    @classmethod
    def build_from_config(id: str, config: AgentConfig, factory: ModelFactory):
        model = factory.create(config.provider, config.model)
        return Agent(id = id, role = config.role, model = model, tools = config.tools)
    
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
