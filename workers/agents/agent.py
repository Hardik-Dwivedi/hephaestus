from workers.base import Worker
from workers.agents.memory import AgentMemory

from memory.memory import Memory
from models.response_schema import ResponseSchema
from models.prompt_schema import PromptSchema
from models.base import BaseModelProvider
from orchestrator.message_queue import TaskQueue 
from workers.agents.proposal_publisher import ProposalPublisher
from tools.schema import ToolDescription, ToolProposal
from tasks.task import Task, TaskProposal
from workers.agents.schema import AgentConfig, AgentRole
import json
import asyncio

class Agent:
    def __init__(self, id: str, role: AgentRole, model: BaseModelProvider , tool_descriptions: dict[str, ToolDescription],task_catalog_description: str, publisher: ProposalPublisher, memory: Memory, config = None):

        self.id = id
        self._publisher = publisher
        self._model = model
        self._memory = memory

        self.role = role  
        self.tool_descriptions: dict[str, ToolDescription] = tool_descriptions
        self.task_catalog_description = task_catalog_description

        self._running = False
        self._task_queue = TaskQueue()
        self._current_task: Task | None = None
        self._config: AgentConfig | None = config
  
    async def add_task(self, task: Task):
        await self._task_queue.push(task)

    def snapshot(self):
        queued_tasks = self._task_queue.snapshot()
        pending_tasks = list(queued_tasks)
        if self._current_task is not None:
            pending_tasks.append(self._current_task)
        return {
            "queued_tasks": pending_tasks,
        }

    def restore(self, state: dict):
        self._task_queue.restore(state.get("queued_tasks", []))
        self._current_task = None
    
    async def run(self):
        self._running = True
        while self._running:

            task = await self._task_queue.pop()
            self._current_task = task
            try:
                proposal = await self._perform_task(task)

                await self._publisher.publish(proposal)
            except asyncio.CancelledError as e:
                raise
            except Exception as e:
                print(str(e))
            finally:
                if self._current_task is task:
                    self._current_task = None

    async def _perform_task(self, task: Task) -> TaskProposal:
        prompt = PromptSchema(
                    role= self.role,
                    role_description= AgentRole.get_description(self.role),
                    objective= task.objective,
                    context= task.context,
                    tools= self.tool_descriptions,
                    memory= task.memory,
                    task_catalog_description= self.task_catalog_description
                ).generate_prompt()
        try:
            self._memory.log_task_running(task) 

            response: ResponseSchema = await self._model.generate(prompt)
            
            conversation_memory = task.memory.copy()
            conversation_memory.append(response.summary)

            tool = None
            if response.tool:
                tool = ToolProposal(tool_name=response.tool.tool_name, arguments=json.loads(response.tool.arguments_json))
            task_proposal = TaskProposal(
                action_id= task.action_id,
                proposer_agent_id=self.id,                
                parent_task_id= task.id,
                objective= response.objective,
                context= response.context,
                memory = conversation_memory ,
                task_type= response.task_type,
                tool=tool,
            )
            

            self._memory.log_task_completed(task, summary= response.summary)  
            
            return task_proposal 
        
        except Exception as e:
            self._memory.log_task_failed(task, str(e))
            raise

class Agent(Worker):
    def __init__(self, id,role: AgentRole, model: BaseModelProvider, config: AgentConfig, memory: AgentMemory = AgentMemory()):
        super().__init__(id)
        
        self._memory = memory
        self._model = model
        self._config = config
        self._role = role

    @classmethod
    def build_from_spec(cls):
        super().build_from_spec()

        