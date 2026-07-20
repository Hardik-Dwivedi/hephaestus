from dataclasses import dataclass
from enum import Enum

from nodes.agents.schema import AgentRole

class TaskCategoryName(str, Enum):
    PLANNING = "planning"
    ANALYSIS = "analysis"
    CODING = "coding"
    VERIFICATION = "verification"
    TOOL = "tool"

@dataclass
class TaskCategory():
    name: TaskCategoryName
    agent_role: AgentRole


TASK_CATEGORIES = {
    TaskCategoryName.PLANNING: TaskCategory(TaskCategoryName.PLANNING, AgentRole.PLANNER),
    TaskCategoryName.ANALYSIS: TaskCategory(TaskCategoryName.ANALYSIS, AgentRole.RESEARCHER),
    TaskCategoryName.CODING: TaskCategory(TaskCategoryName.CODING, AgentRole.CODER),
    TaskCategoryName.VERIFICATION: TaskCategory(TaskCategoryName.VERIFICATION, AgentRole.REVIEWER),
    TaskCategoryName.TOOL: TaskCategory(TaskCategoryName.TOOL, AgentRole.SUPERVISOR),
}