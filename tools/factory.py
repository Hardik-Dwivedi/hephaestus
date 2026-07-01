from .library import ToolLibrary
from .base import BaseTool


class ToolFactory:

    @classmethod
    def build(cls, tool_name: str) -> BaseTool:
        tool_cls = ToolLibrary.get(tool_name)
        return tool_cls()

    @classmethod
    def build_all(
        cls,
        tool_names: list[str]
    ) -> dict[str, BaseTool]:

        tools: dict[str, BaseTool] = {}

        for name in tool_names:
            tools[name] = cls.build(name)

        return tools
