
from memory.action import Action
from memory.schema import ActionSchema

class Memory:
    def __init__(self):

        self.action_logs: dict[str, Action] = {}
    
    @staticmethod
    def build_from_logs(logs: dict[str, ActionSchema]):
        for action_id in logs:
            self.action_logs[action_id] = Action.build_from_log(logs[action_id])

    def addAction(self,id: str, action: Action):
        self.action_logs[id] = action

        return id
    def getAction(self, action_id: str):
        
        return self.action_logs[action_id]
