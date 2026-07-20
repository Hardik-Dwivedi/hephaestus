"""Command request schemas."""
from pydantic import BaseModel, Field


class CommandRequest(BaseModel):
    """Request model for submitting a command to the workspace."""
    
    command: str = Field(
        ...,
        description="The command to execute in the workspace",
        min_length=1,
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "command": "Create a new feature for user authentication"
            }
        }
