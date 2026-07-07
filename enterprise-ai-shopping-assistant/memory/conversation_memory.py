from typing import Dict

conversation_memory: Dict[str, dict] = {}


def save(session_id: str, key: str, value):

    if session_id not in conversation_memory:
        conversation_memory[session_id] = {}

    conversation_memory[session_id][key] = value


def load(session_id: str, key: str):

    if session_id not in conversation_memory:
        return None

    return conversation_memory[session_id].get(key)


def clear(session_id: str):

    conversation_memory.pop(session_id, None)