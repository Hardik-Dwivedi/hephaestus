from typing import List

from .schemas import ActionMemorySchema

class Memory:
    def __init__(self,memory: List[ActionMemorySchema]):

        self.memory = memory
