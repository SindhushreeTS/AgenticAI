from schemas.conversation import ChatMessage


class ConversationMemory:
    """
    Temporary in-memory conversation store.
    Will be replaced by SQLite in Phase C2.
    """

    def __init__(self):
        self._memory = {}

    def load(self, conversation_id: str):

        return self._memory.get(conversation_id, [])

    def save(
        self,
        conversation_id: str,
        role: str,
        content: str,
    ):

        if conversation_id not in self._memory:
            self._memory[conversation_id] = []

        self._memory[conversation_id].append(

            ChatMessage(
                role=role,
                content=content
            )

        )

    def clear(self, conversation_id: str):

        self._memory.pop(conversation_id, None)