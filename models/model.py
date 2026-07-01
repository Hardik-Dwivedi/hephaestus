from models.response_schema import ResponseSchema
from abc import ABC, abstractmethod

class BaseModelProvider(ABC):

    @abstractmethod
    async def generate(
            self,
            prompt: str,
            response_schema: type[ResponseSchema]
            ) -> ResponseSchema:
        pass




