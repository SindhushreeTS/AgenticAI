from pydantic import BaseModel
from typing import List


class ChatMessage(BaseModel):

    role: str

    content: str


class Conversation(BaseModel):

    conversation_id: str

    messages: List[ChatMessage] = []