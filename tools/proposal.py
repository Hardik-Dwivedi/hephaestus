from pydantic import BaseModel
from typing import Any

class ToolProposal(BaseModel):
    name: str
    arguments: dict[str, Any]
