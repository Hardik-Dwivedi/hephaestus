from memory.memory import Memory
from models.response_schema import ResponseSchema
from models.prompt_schema import PromptSchema
from models.base import BaseModelProvider
from orchestrator.message_queue import TaskQueue 
from agents.proposal_publisher import ProposalPublisher
from tools.schema import ToolDescription
from workspace.task import Task, TaskProposal, TaskStatus

class Agent:
    def __init__(self, id: str, role: str, model: BaseModelProvider , tool_descriptions: dict[str, ToolDescription],task_catalog_description: str, publisher: ProposalPublisher, memory: Memory):

        self.id = id
        self._publisher = publisher
        self._model = model
        self._memory = memory

        self.role = role
        self.tool_descriptions: dict[str, ToolDescription] = tool_descriptions
        self.task_catalog_description = task_catalog_description

        self._running = False
        self._task_queue = TaskQueue()

    async def add_task(self, task: Task):
        await self._task_queue.push(task)
    
    async def run(self):
        self._running = True
        while self._running:

            task = await self._task_queue.pop()
            try:
                proposal = await self._perform_task(task)

                await self._publisher.publish(proposal)
            except Exception as e:
                print(str(e))

    async def _perform_task(self, task: Task) -> TaskProposal:
        prompt = PromptSchema(
                    role= self.role,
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

            task_proposal = TaskProposal(
                action_id= task.action_id,
                proposer_agent_id=self.id,                
                parent_task_id= task.id,
                objective= response.objective,
                context= response.context,
                memory = conversation_memory ,
                task_type= response.task_type
            )
            


            self._memory.log_task_completed(task, summary= response.summary)  
            
            return task_proposal 
        
        except Exception as e:
            self._memory.log_task_failed(task, str(e))
            raise
