from typing import Type
from dataclasses import dataclass

from tools.base import BaseTool
from tools.utils.filesystem import ReadFileTool, WriteFileTool, ListDirectoryTool
from tools.utils.execution import BashTool, GitTool, PythonReplTool
from tools.utils.user import AskUserTool


class ToolLibrary:

    registry: dict[str, Type[BaseTool]] = {
            ReadFileTool.name: ReadFileTool,
            WriteFileTool.name: WriteFileTool,
            ListDirectoryTool.name: ListDirectoryTool,
            AskUserTool.name: AskUserTool,
            PythonReplTool.name: PythonReplTool,
            BashTool.name: BashTool,
            GitTool.name: GitTool,
            }

    @classmethod
    def get(cls, name: str) -> Type[BaseTool]:
        try:
            return cls.registry[name]
        except KeyError:
            raise ValueError(f"Unknown tool '{name}'.")
    
    @classmethod
    def contains(cls, name: str) -> bool:
        return name in cls.registry

    @classmethod
    def available_tools(cls) -> list[str]:
        return sorted(cls.registry.keys())


