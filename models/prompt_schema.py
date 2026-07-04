from pydantic import BaseModel
from typing import Any

from tools.schema import ToolDescription

from textwrap import dedent

class PromptSchema(BaseModel):
    role: str
    objective: str
    context: Any
    tools: dict[str, ToolDescription]
    memory: list[str] | None = None
    task_catalog_description: str

    def _generate_tool_prompt(self) -> str:
        if not self.tools:
            return "No tools are available."

        sections = []

        for tool in self.tools.values():
            schema = tool.parameters.model_json_schema()

            parameters = []

            properties = schema.get("properties", {})
            required = set(schema.get("required", []))

            for name, prop in properties.items():
                required_str = "Required" if name in required else "Optional"

                parameters.append(
                    f"- {name} ({prop.get('type', 'any')}, {required_str})"
                    f": {prop.get('description', 'No description.')}"
                )

            sections.append(
                dedent(f"""
                Tool: {tool.name}

                Purpose:
                {tool.description}

                Parameters:
                {'\n'.join(parameters)}
                """).strip()
            )

        return "\n\n".join(sections)

    def _generate_memory_prompt(self) -> str:
        if not self.memory:
            return "No relevant memory."

        return str(self.memory)

    def _generate_response_prompt(self) -> str:
        return dedent("""
        You MUST return exactly one JSON object.

        The JSON object has the following fields.

        objective (string)
            The objective of the NEXT task that should be executed.

        task_type (string)
            The type of the next task.
            It MUST be one of the allowed task types listed above.

        context (object)
            A dictionary containing every piece of information required
            by the next executor.

            If the task is a workspace task such as read_file or
            write_to_file, the context MUST contain the required tool
            arguments.

        summary (string)
            A concise summary describing the reasoning or work that
            produced this proposal.

        Return ONLY the JSON object.
        Do NOT wrap it inside markdown.
        """).strip()

    def generate_prompt(self) -> str:

        return dedent(f"""
        You are the {self.role} agent.

        Your responsibility is to produce the single BEST next task
        required to move the overall objective closer to completion.

        =====================================================
        OBJECTIVE
        =====================================================

        {self.objective}

        =====================================================
        CURRENT CONTEXT
        =====================================================

        {self.context}

        =====================================================
        RELEVANT MEMORY
        =====================================================

        {self._generate_memory_prompt()}

        =====================================================
        AVAILABLE TOOLS
        =====================================================

        {self._generate_tool_prompt()}

        =====================================================
        ALLOWED TASK TYPES
        =====================================================

        {self.task_catalog_description}

        =====================================================
        RESPONSE FORMAT
        =====================================================

        {self._generate_response_prompt()}

        =====================================================
        GENERAL RULES
        =====================================================

        - Produce exactly ONE next task.
        - Do not skip required workspace operations.
        - Do not invent tools.
        - Do not invent task types.
        - Use the context field to pass structured information to the
          next executor.
        - The summary should explain why this next task was chosen.
        """).strip()
    
