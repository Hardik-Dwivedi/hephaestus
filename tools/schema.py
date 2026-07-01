from pydantic import BaseModel

class ToolDescription(BaseModel):

    name: str
    description: str
    parameters: type[BaseModel]


