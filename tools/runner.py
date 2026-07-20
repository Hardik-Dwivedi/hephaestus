import asyncio
from queue import Queue

from tools.base import BaseTool
from tools.schema import ToolProposal

# Synchronous Tool Runner (at least for now)
class ToolRunner:

    def __init__(self,  tools: dict[str, BaseTool]):
        self._tools: dict[str, BaseTool] = tools

    

    async def run_tool(self, proposal: ToolProposal):
        tool = self._tools[proposal.name]

        output = await tool.execute(**proposal.arguments)
        
        return output

    


