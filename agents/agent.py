from typing import Tuple

from .schemas import TaskFromAgent, TaskToAgent, AgentResult, AgentConfig

class Agent:
    def __init__(self, id, role, provider, model, tools):
        self.id = id
        self.role = role
        self.provider = provider
        self.model = model
        self.tools_list = tools

    @staticmethod
    def builf_from_config(id: str, config: AgentConfig):
        return Agent(id = id, role = config.role, model = config.model)
    
    async def perform(self, task:TaskToAgent, memory) -> AgentResult:
        
        prompt = """"""

        try:
            response = await model.get_response(prompt)

            task_dict = {
                **response,
                "memory_update": {
                    **task.context
                }
            }

            agent_result = AgentResult.model_validate(task_dict)
            return agent_result
        
        except Exception as e:
            print(str(e))
            raise