from workers.agents.schema import AgentConfig, AgentRole
from models.models import GeminiConfig

CORE_PLANNER_CONFIG = AgentConfig(
    role = AgentRole.PLANNER,
    model= GeminiConfig(
        provider= "gemini",
        model= "gemini-2.5-flash",
        key= None,
        temperature= 0.2
    ),
    tools= []
)

CORE_REVIEWER_CONFIG = AgentConfig(
    role = AgentRole.REVIEWER,
    model= GeminiConfig(
        provider= "gemini",
        model= "gemini-2.5-flash",
        key= None,
        temperature= 0.1
    ),
    tools= []
)