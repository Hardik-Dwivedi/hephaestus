from abc import ABC, abstractmethod
from typing import Type
from pydantic import BaseModel
from tools.schema import ToolDescription, ToolParameterSchema

class BaseTool(ABC):

    name: str
    description: str
    parameter_schema: type[ToolParameterSchema]

    @abstractmethod
    def execute(self, **kwargs):
        pass
   
    @classmethod
    def get_schema(cls) -> ToolDescription:
        return ToolDescription(
                name= cls.name,
                description= cls.description,
                parameters= cls.parameter_schema
                )


