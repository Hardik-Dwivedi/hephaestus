from __future__ import annotations

import ast
import contextlib
import io
import subprocess
import traceback
from pathlib import Path

from pydantic import BaseModel, Field

from tools.base import BaseTool
from tools.schema import ToolParameterSchema

def _resolve_cwd(cwd: str | None) -> Path:
    path = Path(cwd) if cwd else Path.cwd()

    if not path.exists():
        raise FileNotFoundError(path)

    if not path.is_dir():
        raise NotADirectoryError(path)

    return path


def _stringify_result(value):
    if value is None or isinstance(value, (str, int, float, bool, list, dict)):
        return value

    return repr(value)


def _run_subprocess(command: list[str] | str, cwd: Path, timeout: float | None = None):
    try:
        completed = subprocess.run(
            command,
            cwd=str(cwd),
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
            shell=isinstance(command, str),
        )

        return {
            "status": "success" if completed.returncode == 0 else "error",
            "cwd": str(cwd),
            "command": command,
            "return_code": completed.returncode,
            "stdout": completed.stdout,
            "stderr": completed.stderr,
        }
    except subprocess.TimeoutExpired as exc:
        return {
            "status": "timeout",
            "cwd": str(cwd),
            "command": command,
            "return_code": None,
            "stdout": exc.stdout or "",
            "stderr": exc.stderr or "",
            "timeout": timeout,
        }


class BashArgs(ToolParameterSchema):
    command: str = Field(description="Shell command to execute.")
    cwd: str | None = Field(default=None, description="Working directory for the command.")
    timeout: float | None = Field(default=None, ge=0, description="Optional timeout in seconds.")


class BashTool(BaseTool):
    name = "bash"
    description = "Executes a shell command in the workspace environment."
    parameter_schema = BashArgs

    def execute(self, **kwargs):
        args = self.parameter_schema.model_validate(kwargs)
        cwd = _resolve_cwd(args.cwd)

        return _run_subprocess(args.command, cwd=cwd, timeout=args.timeout)


class PythonReplArgs(ToolParameterSchema):
    code: str = Field(description="Python code to execute.")
    cwd: str | None = Field(default=None, description="Working directory for the code execution.")


class PythonReplTool(BaseTool):
    name = "python_repl"
    description = "Executes Python code and returns captured output."
    parameter_schema = PythonReplArgs

    def execute(self, **kwargs):
        args = self.parameter_schema.model_validate(kwargs)
        cwd = _resolve_cwd(args.cwd)

        namespace = {
            "__name__": "__main__",
            "__file__": str(cwd / "<python_repl>"),
            "__builtins__": __builtins__,
        }
        stdout_buffer = io.StringIO()
        stderr_buffer = io.StringIO()

        try:
            with contextlib.redirect_stdout(stdout_buffer), contextlib.redirect_stderr(stderr_buffer):
                module = ast.parse(args.code, mode="exec")

                if module.body and isinstance(module.body[-1], ast.Expr):
                    prefix = ast.Module(body=module.body[:-1], type_ignores=[])
                    exec(compile(prefix, filename="<python_repl>", mode="exec"), namespace)
                    result = eval(
                        compile(ast.Expression(module.body[-1].value), filename="<python_repl>", mode="eval"),
                        namespace,
                    )
                else:
                    exec(compile(module, filename="<python_repl>", mode="exec"), namespace)
                    result = None

            return {
                "status": "success",
                "cwd": str(cwd),
                "stdout": stdout_buffer.getvalue(),
                "stderr": stderr_buffer.getvalue(),
                "result": _stringify_result(result),
            }
        except Exception:
            return {
                "status": "error",
                "cwd": str(cwd),
                "stdout": stdout_buffer.getvalue(),
                "stderr": stderr_buffer.getvalue(),
                "traceback": traceback.format_exc(),
            }


class GitArgs(ToolParameterSchema):
    args: list[str] = Field(
        min_length=1,
        description="Git arguments excluding the git executable itself.",
    )
    cwd: str | None = Field(default=None, description="Working directory for the git command.")
    timeout: float | None = Field(default=None, ge=0, description="Optional timeout in seconds.")


class GitTool(BaseTool):
    name = "git"
    description = "Executes a git command in the current repository."
    parameter_schema = GitArgs

    def execute(self, **kwargs):
        args = self.parameter_schema.model_validate(kwargs)
        cwd = _resolve_cwd(args.cwd)

        return _run_subprocess(["git", *args.args], cwd=cwd, timeout=args.timeout)