from pathlib import Path
from pydantic import BaseModel, Field

from tools.base import BaseTool
from tools.schema import ToolParameterSchema

class ReadFileArgs(ToolParameterSchema):
    path: str = Field(description="Path to the file to read.")

class ReadFileTool(BaseTool):

    name = "read_file"
    description = "Reads the contents of a file."
    parameter_schema = ReadFileArgs

    def execute(self, **kwargs):
        args = self.parameter_schema.model_validate(kwargs)

        path = Path(args.path)

        if not path.exists():
            raise FileNotFoundError(path)

        return path.read_text()


class WriteFileArgs(ToolParameterSchema):
    path: str = Field(description="Path of the file.")
    content: str = Field(description="Text to write.")

class WriteFileTool(BaseTool):

    name = "write_file"
    description = "Writes text to a file."
    parameter_schema = WriteFileArgs

    def execute(self, **kwargs):
        args = self.parameter_schema.model_validate(kwargs)

        path = Path(args.path)
        path.parent.mkdir(parents=True, exist_ok=True)

        path.write_text(args.content)

        return {
            "status": "success",
            "path": str(path)
        }
    
class ListDirectoryArgs(ToolParameterSchema):
    path: str = Field(description="Directory to inspect.")

class ListDirectoryTool(BaseTool):

    name = "list_directory"
    description = "Lists the contents of a directory."
    parameter_schema = ListDirectoryArgs

    def execute(self, **kwargs):
        args = self.parameter_schema.model_validate(kwargs)

        path = Path(args.path)

        return sorted(
            str(child)
            for child in path.iterdir()
        )
