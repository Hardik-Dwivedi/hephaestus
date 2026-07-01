from typing import Type

from tools.base import BaseTool
from tools.filesystem import ReadFileTool, WriteFileTool, ListDirectoryTool
from tools.user import AskUserTool

class ToolLibrary:

    _registry: dict[str, Type[BaseTool]] = {
            ReadFileTool.name: ReadFileTool,
            WriteFileTool.name: WriteFileTool,
            ListDirectoryTool.name: ListDirectoryTool,
            AskUserTool.name: AskUserTool
            }

    @classmethod
    def register(cls, name: str, tool_class: Type[BaseTool]) -> None:
        if name in cls._registry:
            raise ValueError(f"Tool {name} already exists.")

        cls._registry[name] = tool_class

    @classmethod
    def get(cls, name: str) -> Type[BaseTool]:
        try:
            return cls._registry[name]
        except KeyError:
            raise ValueError(f"Unknown tool '{name}'.")
    
    @classmethod
    def contains(cls, name: str) -> bool:
        return name in cls._registry

    @classmethod
    def available_tools(cls) -> list[str]:
        return sorted(cls._registry.keys())


