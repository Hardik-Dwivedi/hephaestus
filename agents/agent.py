
from ..models.schema import ResponseSchema
from .schemas import TaskToAgent, AgentResult, AgentConfig
from ..models.model import BaseModelProvider
from ..models.model_factory import ModelFactory

class Agent:
    def __init__(self, id: str, role: str, model: BaseModelProvider , tools):
        self.id = id
        self.role = role
        self.model = model
        self.tools_list = tools

    @staticmethod
    def builf_from_config(id: str, config: AgentConfig, factory: ModelFactory):
        model = factory.create(config.provider, config.model)
        return Agent(id = id, role = config.role, model = model, tools = config.tools)
    
    async def perform(self, task:TaskToAgent) -> AgentResult:
        
        prompt = """"""

        try:
            response: ResponseSchema = await self.model.generate(prompt)

            task_dict = {
                **response.model_dump(),
                "memory_update": {
                    **task.context
                }
            }

            agent_result = AgentResult.model_validate(task_dict)
            return agent_result
        
        except Exception as e:
            print(str(e))
            raise
