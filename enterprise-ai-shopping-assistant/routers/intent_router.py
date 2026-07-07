from crewai import LLM

from config import MODEL_NAME
from config import OLLAMA_BASE_URL


llm = LLM(
    model=f"ollama/{MODEL_NAME}",
    base_url=OLLAMA_BASE_URL,
    temperature=0,
)


def detect_intent(query: str) -> str:
    """
    Returns one of:
        SEARCH
        PURCHASE
        RECOMMENDATION
    """

    prompt = f"""
You are an Intent Classifier.

Return ONLY ONE WORD.

SEARCH
PURCHASE
RECOMMENDATION

User Question:

{query}

Rules:

If user asks

buy
price
search
available
show products

Return SEARCH

If user asks

purchased
already bought
purchase history
ordered before

Return PURCHASE

If user asks

best
recommend
compare
which one
better

Return RECOMMENDATION

Return only one word.
"""

    result = llm.call(prompt)

    return result.strip().upper()