from argparse import Action
from enum import Enum
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Any, Optional
from dataclasses import dataclass

from nodes.agents.schema import AgentRole
from tools.schema import ToolProposal
from tasks.definition import TaskDefinition, TaskType, STANDARD_TASK_DEFINITIONS
from tasks.category import TaskCategoryName
from tasks.schema import TaskConfig

class TaskCatalog:

    def __init__(
        self,
        definitions: dict[TaskType, TaskDefinition]
    ):
        self.definitions = definitions
        self.description = self._build_catalog_description() 

    @classmethod
    def build_from_config(cls, task_configs: list[TaskConfig]):
        definitions = {}
        for config in task_configs:
            if config.policy is None:
                definitions[config.type] = STANDARD_TASK_DEFINITIONS[config.type]
            else:
                definitions[config.type] = TaskType.set_policy(config.type, config.policy)

        return cls(definitions)
    
    def get_definition(self, task_type: TaskType) -> TaskDefinition:
        return self.definitions[task_type]

    def get_policy(self, task_type: TaskType):
        definition = self.get_definition(task_type)

        return definition.policy

    def _build_catalog_description(self) -> str:

        sections = []

        for category in TaskCategoryName:

            category_tasks = [
                (task_type, definition)
                for task_type, definition in self.definitions.items()
                if definition.category.name == category
            ]

            if not category_tasks:
                continue

            lines = [
                f"{category.value.upper()} TASKS",
                "-" * (len(category.value) + 6)
            ]

            for task_type, definition in category_tasks:
                lines.append(
                    f"- {task_type.value}: {definition.description}"
                )

            sections.append("\n".join(lines))

        return "\n\n".join(sections)
    
    def snapshot(self):
        snap = { task_type: definition.model_dump() for task_type, definition in self._definitions.items()}

        return snap

class TaskStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class TaskLog(BaseModel):
    """
    Immutable record of a task state transition.
    """

    id: str

    task_id: str
    action_id: str

    agent_id: str

    status: TaskStatus

    summary: str = ""

    timestamp: datetime 

class TaskProposal(BaseModel):
    action_id: str = "ROOT"
    parent_task_id: str | None = None
    proposer_agent_id: str

    objective: str
    task_type: TaskType

    context: list
    memory: list[str] = Field(default_factory= list)
    tool: ToolProposal | None = None

class Task(BaseModel):

    id: str

    action_id: str
    parent_task_id: Optional[str] = None

    agent_id: str

    objective: str
    task_type: TaskType

    context: str
    memory: list[str] = Field(default_factory=list)

    status: TaskStatus
    log_count: int  = 0

        
    def generateLog(self):
        
        log = TaskLog(
                id = f"{self.id}.log.{self.log_count}",
                action_id= self.action_id,
                task_id= self.id,
                agent_id= self.agent_id,
                status= self.status,
                timestamp= datetime.now() 
                )
        self.log_count += 1
        return log
