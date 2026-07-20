from dataclasses import dataclass

from tools.library import ToolLibrary
from tools.base import BaseTool

class ToolFactory:

    registry: dict[str, BaseTool] = {}

    @classmethod
    def build(cls, tool_name: str):
        tool_cls = ToolLibrary.get(tool_name)

        return tool_cls()

    @classmethod
    def build_all(
        cls,
        tool_names: list[str]
    ):

        tools: dict[str, BaseTool] = {}

        for name in tool_names:
            tools[name] = cls.build(name)


        return tools
    