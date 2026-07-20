"""Runtime status and checkpoint schemas."""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any


class RuntimeStatus(BaseModel):
    """Current status of the workspace """
    
    runtime_status: str = Field(
        ...,
        description="Current runtime state (IDLE, STARTING, RUNNING, PAUSING, PAUSED, STOPPING, STOPPED)",
    )
    workspace_name: str = Field(
        ...,
        description="Name of the workspace",
    )
    running: bool = Field(
        ...,
        description="Whether the runtime is currently executing",
    )
    pending_tasks: int = Field(
        ...,
        description="Number of tasks waiting in the task queues",
    )
    pending_proposals: int = Field(
        ...,
        description="Number of proposals waiting in the proposal queue",
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "runtime_status": "RUNNING",
                "workspace_name": "default-workspace",
                "running": True,
                "pending_tasks": 5,
                "pending_proposals": 2,
            }
        }
