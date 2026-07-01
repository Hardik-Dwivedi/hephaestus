from models.response_schema import ResponseSchema
from models.factory import ModelFactory
from models.model import BaseModelProvider

class LanguageInterpreter():

    def __init__(self,provider: str, model_name: str ):
        self.model: BaseModelProvider = ModelFactory.build({"provider": "OpenAI", "model": "gpt-5o"})

    async def interpret(self, command: str, response_schema: type[ResponseSchema]) -> ResponseSchema:

        prompt = f"""
        Read the following command and explaing the **objective**, relevant **context**, and an **objective_label**, as per the given format, to be given to a Planning Agent for delegation and planning.
        The objective label are to be chosen from the following list and describe the nature of task given:
        {[label.value for label in ObjectiveLabel]}

        Command: {command}

        Format: {response_schema.model_json_schema()}
        """

        response = await self.model.generate(prompt)
        
        response_obj = ResponseSchema.model_validate_strings(response)

        return response_obj



