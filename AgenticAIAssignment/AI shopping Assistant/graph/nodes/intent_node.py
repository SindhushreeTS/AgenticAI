#from graph.prompts import INTENT_PROMPT
from graph.state import ShoppingState
from models.llm import llm


def detect_intent_node(state):

    prompt = f"""
You are an AI shopping assistant.

Classify the user's intent.

Possible intents:

- recommendation
- compare
- cart
- greeting
- general_chat

Return ONLY one word.

User:
{state["user_query"]}
"""

    response = llm.invoke(prompt)

    return {
        "intent": response.content.strip().lower()
    }