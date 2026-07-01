from pydantic import BaseModel
from typing import List, Any, Tuple

from agents.schemas import AgentConfig
from memory.schema import ActionSchema
from workspace.task import TaskDefinition, TaskType

class WorkspaceConfig(BaseModel):
    name: str
    repositories: List[str] = []
    agents: List[AgentConfig]
    tools: List[str]
    memory: dict[str, ActionSchema]
    task_definitions: dict[TaskType, TaskDefinition]
