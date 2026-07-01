from enum import Enum
from pydantic import BaseModel 

from ..models.schema import ModelConfig

class AgentConfig(BaseModel):
    role: str
    model_config: ModelConfig 
    tools: list[str]

class AgentClass(str, Enum):
    pass
