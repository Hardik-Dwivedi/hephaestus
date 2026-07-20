from collections import deque
import importlib
from typing import Any

from models.base import BaseModelProvider
from models.response_schema import ResponseSchema
from models.schema import ModelConfig, GeminiConfig


class MockProvider(BaseModelProvider):

    def __init__(self, config: ModelConfig):
        super().__init__(config)
        self._responses: deque[Any] = deque()

    def push_response(self, response: Any) -> None:
        self._responses.append(response)

    async def generate(
        self,
        prompt: str,
        response_schema: type[ResponseSchema] | None = None,
    ) -> ResponseSchema:

        if not self._responses:
            raise RuntimeError("MockProvider has no queued responses.")

        response = self._responses.popleft()

        if isinstance(response, ResponseSchema):
            return response

        if isinstance(response, str):
            schema = response_schema or ResponseSchema
            return schema.model_validate_json(response)

        schema = response_schema or ResponseSchema
        return schema.model_validate(response)


class GeminiProvider(BaseModelProvider):

    def __init__(self, config: GeminiConfig):
        super().__init__(config)
        self._genai = importlib.import_module("google.genai")
        self.client = self._genai.Client(api_key=config.key)

    async def generate(
        self,
        prompt: str,
        response_schema: type[ResponseSchema] | None = None,
    ) -> ResponseSchema:

        response_schema = response_schema or ResponseSchema

        try:
            response = await self.client.aio.models.generate_content(
                model=self.config.model,
                contents=prompt,
                config=self._genai.types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=response_schema,
                ),
            )

        except Exception as e:
            raise RuntimeError(f"Gemini generation failed: {e}") from e

        if response.parsed is None:
            raise RuntimeError(
                f"Gemini returned an invalid {response_schema.__name__}."
            )

        return response.parsed
    
from openai import AsyncOpenAI
from pydantic import ValidationError

from models.base import BaseModelProvider
from models.schema import ModelConfig
from models.prompt_schema import PromptSchema
from models.response_schema import ResponseSchema

class OpenAICompatibleProvider(BaseModelProvider):
    base_url = "https://api.openai.com/v1"
    def __init__(self, config: ModelConfig):
        super().__init__(config)

        self.client = AsyncOpenAI(
            api_key=config.key,
        )

    async def generate(
        self,
        prompt: PromptSchema,
    ) -> ResponseSchema:
        try:
            response = await self.client.responses.parse(
                model=self.config.model,
                input=prompt,
                text_format=ResponseSchema,
            )

            return response.output_parsed

        except ValidationError as e:
            raise RuntimeError(f"Failed to parse model response: {e}") from e

        except Exception as e:
            raise RuntimeError(f"Generation failed: {e}") from e
        
import json
from typing import Type

import httpx

class OllamaProvider(BaseModelProvider):

    def __init__(self, config: ModelConfig):
        super().__init__(config)

        self.base_url = "http://localhost:11434"

        self.client = httpx.AsyncClient(
            base_url=self.base_url,
            timeout=300,
        )

    async def generate(
        self,
        prompt: str
    ) -> ResponseSchema:

        response = await self.client.post(
            "/api/chat",
            json={
                "model": self.config.model,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
                "stream": False,
                "format": ResponseSchema.model_json_schema(),
                # "options": {
                #     "temperature": self.config. if self.config.temperature else 0,
                # },
            },
        )

        response.raise_for_status()

        payload = response.json()

        content = payload["message"]["content"]

        try:
            data = json.loads(content)
        except json.JSONDecodeError as e:
            raise RuntimeError(
                f"Ollama returned invalid JSON:\n{content}"
            ) from e

        return ResponseSchema.model_validate(data)

    async def close(self):
        await self.client.aclose()