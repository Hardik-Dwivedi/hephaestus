from pydantic import BaseModel

class ToolResult(BaseModel):
    success: bool = True
    output: str
    artifacts: list = [],
