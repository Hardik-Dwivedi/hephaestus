from pydantic import BaseModel
from typing import List, Annotated, Optional
from datetime import datetime
from enum import Enum

from ..agents.schemas import TaskLog

class ActionMemorySchema(BaseModel):
    start_timestamp: Annotated[datetime,  "Datetime of command initialization"]
    end_timestamp: Annotated[datetime, "Datetime of command completion"]
    task_sequence: List[TaskLog]
    action_summary: str

