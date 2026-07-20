from workers.response import Response

CONV_DELIM = '\n' + ('-' *30) + '\n'

class AgentMemory:
    def __init__(self, transcript: list[dict[str, str]]):
        self.transcript = transcript

    @classmethod
    def load_transcript(cls, transcript: str):

        statements = transcript.split('\n' + CONV_DELIM + '\n')

        conv_list = []
        for statement in statements:
            source, data = statement.split(':', 1)
            conv_list.append(
                {
                    source: data
                }
            )

        return cls(conv_list)
    
    def generate_transcript(self, window_size: int = 5) -> str:
        recent_messages = self.transcript[-window_size: ] if window_size else self.transcript
        lines = [f" {msg['sender']}: {msg['content']}" for msg in recent_messages]

        return CONV_DELIM.join(lines)
    
    def add_response_msg(self, response: AgentResponse):
        self.transcript.append()

    def add_input_msg(self, source: str, data: str):
        self.transcript.append({
            "sender": source,
            "content": data
        })