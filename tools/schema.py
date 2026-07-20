from pydantic import BaseModel
from typing import Any,Type

class ToolParameterSchema(BaseModel):
    pass

class ToolDescription(BaseModel):
    name: str
    description: str
    parameters: type[ToolParameterSchema]

class ToolProposalFromModel(BaseModel):

    tool_name: str
    arguments_json: str

class ToolProposal(BaseModel):
    tool_name: str
    arguments: dict[str, Any]