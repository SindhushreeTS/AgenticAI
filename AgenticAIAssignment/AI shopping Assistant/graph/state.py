from typing import TypedDict, Optional
from schemas.product import Product


class ShoppingState(TypedDict):

    # Current user message
    user_query: str

    # New
    conversation_id: str

    # New
    chat_history: list

    intent: Optional[str]

    filters: dict

    missing_fields: list

    products: list[Product]

    response: str