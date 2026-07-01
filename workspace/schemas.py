from pydantic import BaseModel
from typing import List, Any, Tuple

from ..agents.schemas import AgentConfig
from ..memory.schemas import ActionMemorySchema
from ..agents.task import TaskDefinition, TaskType

class AgentGraphConfig(BaseModel):
    nodes: List[str]
    edges: dict[str, List[Tuple[str, str]]]

class WorkspaceConfig(BaseModel):
    name: str
    repositories: List[str] = []
    agents: List[AgentConfig]
    agent_graph: AgentGraphConfig
    tools: List[str]
    memory: List[ActionMemorySchema]
    task_definitions: dict[TaskType, TaskDefinition]
