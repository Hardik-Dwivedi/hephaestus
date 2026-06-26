from pydantic import BaseModel, Field
from typing import Any

class ResponseSchema(BaseModel):
    objective: str
    context: dict[str, Any] = Field(default_factory= dict)
    summary: str
