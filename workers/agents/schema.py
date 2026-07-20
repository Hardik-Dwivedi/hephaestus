from pydantic import BaseModel 
from enum import Enum

from tools.schema import ToolDescription
from models.schema import ModelConfig, GeminiConfig

class AgentRole(str, Enum):
    PLANNER = "planner"
    CODER = "coder"
    REVIEWER = "reviewer"
    RESEARCHER = "researcher"
    SUPERVISOR = "supervisor"
    ROOT = "root"

    @classmethod
    def get_description(cls, role: "AgentRole"):
        return AGENT_ROLE_DESCRIPTION[role]


AGENT_ROLE_DESCRIPTION: dict = {
        AgentRole.PLANNER: "breaks work down and assigns the right next steps",
        AgentRole.CODER: "implements code changes",
        AgentRole.REVIEWER: "inspects code and validates behavior",
        AgentRole.RESEARCHER: "gathers background context",
        AgentRole.SUPERVISOR: "oversees orchestration and coordination",
        AgentRole.ROOT: "overlooks tool execution and task routing"
    }

class AgentClass(BaseModel):
    role: AgentRole
    description: str

class AgentConfig(BaseModel):
    role: AgentRole
    model: ModelConfig | GeminiConfig
    tools: list[str]


