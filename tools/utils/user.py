from pydantic import BaseModel, Field

from tools.base import BaseTool
from tools.schema import ToolParameterSchema

class RequestInformationArgs(ToolParameterSchema):
    question: str = Field(description="Question to ask the user.")


class RequestInformation(BaseTool):

    name = "ask_user"
    description = "Requests information from the user."
    parameter_schema = RequestInformationArgs

    def execute(self, **kwargs):
        args = self.parameter_schema.model_validate(kwargs)

        return {
            "status": "awaiting_user",
            "question": args.question
        }
