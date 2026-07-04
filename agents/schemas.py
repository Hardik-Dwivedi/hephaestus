from pydantic import BaseModel 
from enum import Enum

from tools.schema import ToolDescription
from models.schema import ModelConfig

class AgentRole(str, Enum):
    PLANNER = "planner"
    CODER = "coder"
    REVIEWER = "reviewer"
    RESEARCHER = "researcher"
    SUPERVISOR = "supervisor"

class AgentClass(BaseModel):
    role: AgentRole
    description: str

class AgentConfig(BaseModel):
    role: str
    model: ModelConfig
    tools: list[str]


