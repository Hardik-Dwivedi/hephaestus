from collections import deque
from typing import Deque

from models.base import BaseModelProvider
from models.prompt_schema import PromptSchema
from models.response_schema import ResponseSchema


class MockModel(BaseModelProvider):
    def __init__(self):
        self._responses: Deque[ResponseSchema] = deque()
        self.prompts: list[PromptSchema] = []

    def push_response(self, response: ResponseSchema) -> None:
        """Queue a response to be returned by the next generate() call."""
        self._responses.append(response)

    def push_responses(self, responses: list[ResponseSchema]) -> None:
        """Queue multiple responses."""
        self._responses.extend(responses)

    def clear(self) -> None:
        """Remove all queued responses and recorded prompts."""
        self._responses.clear()
        self.prompts.clear()

    @property
    def queued_response_count(self) -> int:
        return len(self._responses)

    async def generate(self, prompt: PromptSchema) -> ResponseSchema:
        self.prompts.append(prompt)

        if not self._responses:
            raise RuntimeError(
                "MockModel.generate() was called, but no responses have been queued."
            )

        return self._responses.popleft()
