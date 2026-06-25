from pydantic import BaseModel, Field
from typing import List, Optional, Any
from enum import Enum

from ..memory.schemas import ActionMemorySchema

class AgentConfig(BaseModel):
    role: str
    provider: str
    model: str
    tools: List[str]


class TaskStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class TaskFromAgent(BaseModel):
    id: str
    parent_task_id: Optional[str]
    objective: str
    context: dict[str, Any] = Field(default_factory=dict)
    memory: dict[str, Any] = Field(default_factory= dict)


class AgentResult(BaseModel):
    next_task: TaskFromAgent
    summary: str
    memory_updates: dict[str, Any] = Field(default_factory=dict)
    
class TaskToAgent(TaskFromAgent):
    agent_id: str

class TaskLog(BaseModel):
    id: str
    agent_id: str
    parent_task_id: Optional[str] = None
    objective: str
    status: TaskStatus
