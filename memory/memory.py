
from .action import Action

class Memory:
    def __init__(self):

        self.action_logs: dict[str, Action] = {}
    
    @staticmethod
    def build_from_logs(logs: dict[str, Action]):
        self.action_logs = logs

    def addAction(self,id: str, action: Action):
        self.action_logs[id] = action

        return id
    def getAction(self, action_id: str):
        
        return self.action_logs[action_id]
