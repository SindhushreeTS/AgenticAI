from typing import TypedDict

from langgraph.graph import StateGraph, END

from routers.intent_router import detect_intent

from services.search_service import search_products
from services.purchase_service import verify_purchase
from services.recommendation_service import recommend_product


class ShoppingState(TypedDict):
    session_id: str
    query: str
    intent: str
    response: str


# -------------------------
# Intent Node
# -------------------------

def intent_node(state: ShoppingState):

    print("Intent Node")

    state["intent"] = detect_intent(state["query"])

    print(state["intent"])

    return state

# -------------------------
# Search Node
# -------------------------

def search_node(state: ShoppingState):

    result = search_products(
        state["session_id"],
        state["query"]
    )

    state["response"] = str(result)

    return state


# -------------------------
# Purchase Node
# -------------------------

def purchase_node(state: ShoppingState):

    result = verify_purchase(
        state["session_id"],
        state["query"]
    )

    state["response"] = str(result)

    return state


# -------------------------
# Recommendation Node
# -------------------------

def recommendation_node(state: ShoppingState):

    result = recommend_product(
        state["session_id"],
        state["query"]
    )

    state["response"] = str(result)

    return state


# -------------------------
# Router
# -------------------------

def router(state: ShoppingState):

    intent = state["intent"]

    if intent == "SEARCH":
        return "search"

    if intent == "PURCHASE":
        return "purchase"

    return "recommendation"


builder = StateGraph(ShoppingState)

builder.add_node("intent", intent_node)
builder.add_node("search", search_node)
builder.add_node("purchase", purchase_node)
builder.add_node("recommendation", recommendation_node)

builder.set_entry_point("intent")

builder.add_conditional_edges(
    "intent",
    router
)

builder.add_edge("search", END)
builder.add_edge("purchase", END)
builder.add_edge("recommendation", END)

shopping_graph = builder.compile()