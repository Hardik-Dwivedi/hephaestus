from pydantic import BaseModel, Field

from tools.base import BaseTool


class AskUserArgs(BaseModel):
    question: str = Field(description="Question to ask the user.")


class AskUserTool(BaseTool):

    name = "ask_user"
    description = "Requests information from the user."
    parameter_schema = AskUserArgs

    def execute(self, **kwargs):
        args = self.parameter_schema.model_validate(kwargs)

        return {
            "status": "awaiting_user",
            "question": args.question
        }
