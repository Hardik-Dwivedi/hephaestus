from textwrap import dedent

from models.response_schema import ResponseSchema
from models.factory import ModelFactory
from models.base import BaseModelProvider
from models.schema import ModelConfig


class LanguageInterpreter():

    def __init__(self, model_config: ModelConfig | str, task_catalog_description: str):
        config = model_config
        if isinstance(model_config, str):
            config = ModelConfig(provider="mock", model="mock-model")

        self._model: BaseModelProvider = ModelFactory.build(config)
        self.task_catalog_description = task_catalog_description

    async def interpret(self, command: str, response_schema: type[ResponseSchema]) -> ResponseSchema:

        prompt = self.generate_prompt(command, response_schema)

        response = await self._model.generate(prompt)

        if isinstance(response, ResponseSchema):
            return response
        if isinstance(response, str):
            return ResponseSchema.model_validate_json(response)

        return ResponseSchema.model_validate(response)

    def generate_prompt(self,command: str, response_schema: type[ResponseSchema]) -> str:

        return dedent(f"""
    You are the Language Interpreter of a multi-agent orchestration system.

    Your responsibility is to transform a user's natural language command
    into the INITIAL task that should be delegated to the Planning Agent.

    =====================================================
    USER COMMAND
    =====================================================

    {command}

    =====================================================
    YOUR RESPONSIBILITY
    =====================================================

    Determine:

    • objective
      A concise objective describing what the Planning Agent
      should accomplish.

    • context
      A structured dictionary containing every piece of useful
      information extracted from the command.

      Examples include:
      - repositories
      - filenames
      - programming languages
      - technologies
      - user constraints
      - requirements

      If no additional information exists, return an empty object.

    • task_type
      Select the single most appropriate task type from the list below.

    • summary
      A brief summary describing your interpretation of the user's
      request. This summary will become the root action log.

    =====================================================
    ALLOWED TASK TYPES
    =====================================================

    {self.task_catalog_description}

    =====================================================
    RESPONSE FORMAT
    =====================================================

    Return exactly one JSON object matching the following schema.

    {response_schema.model_json_schema()}

    =====================================================
    GENERAL RULES
    =====================================================

    - Return ONLY the JSON object.
    - Do NOT wrap the response in markdown.
    - Do NOT invent task types.
    - The objective should be delegated to the Planning Agent.
    - Extract every useful piece of structured information into the context.
    - The summary should briefly describe the interpreted user request.
    """).strip()

       


