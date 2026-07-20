from pydantic import BaseModel
from typing import List, Any, Tuple

from nodes.agents.schema import AgentConfig
from tasks.definition import TaskType, TaskPolicy
from models.schema import ModelConfig, GeminiConfig
from tasks.schema import TaskConfig

class WorkspaceConfig(BaseModel):
    name: str
    root_dir: str
    repositories: List[str] = []
    interpreter: ModelConfig | GeminiConfig
    agents: List[AgentConfig]
    tools: List[str]
    tasks: list[TaskConfig]
