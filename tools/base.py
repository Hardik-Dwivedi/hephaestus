from abc import ABC, abstractmethod
from typing import Type
from pydantic import BaseModel
from tools.schema import ToolDescription

class BaseTool(ABC):

    name: str
    description: str
    parameter_schema: BaseModel 

    @abstractmethod
    def execute(self, **kwargs):
        pass
   
    @classmethod
    def get_schema(cls) -> ToolDescription:
        return ToolDescription.model_validate({
                "name": cls.name,
                "description": cls.description,
                "parameters": cls.parameter_schema
                })


