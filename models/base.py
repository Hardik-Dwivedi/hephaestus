from models.response_schema import ResponseSchema
from models.schema import ModelConfig
from abc import ABC, abstractmethod

class BaseModelProvider(ABC):
    
    def __init__(self, config: ModelConfig):
        self.config = config
        
    @abstractmethod
    async def generate(
            self,
            prompt: str,
            response_schema: type[ResponseSchema] | None = None,
            ) -> ResponseSchema:
        pass




