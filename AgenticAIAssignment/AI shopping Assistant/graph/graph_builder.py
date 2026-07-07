# graph/graph_builder.py

from langgraph.graph import StateGraph, START, END

from graph.state import ShoppingState
from graph.nodes.chatbot_node import chatbot_node
from graph.nodes.intent_node import detect_intent_node   
from graph.nodes.filter_node import extract_filters_node
from graph.nodes.missing_info_node import check_missing_info_node 
from graph.nodes.ask_user_node import ask_user_node
from graph.nodes.search_products_node import search_products_node
from graph.nodes.recommendation_node import recommendation_node

from graph.routers import (
    route_intent,
    route_missing_info,
)

builder = StateGraph(ShoppingState)

# Nodes
builder.add_node("intent", detect_intent_node)
builder.add_node("chatbot", chatbot_node)
builder.add_node("extract_filters", extract_filters_node)
builder.add_node("check_missing", check_missing_info_node)
builder.add_node("ask_user", ask_user_node)
builder.add_node("search_products", search_products_node)
builder.add_node("recommendation", recommendation_node)

# Start
builder.add_edge(START, "intent")

# Intent routing
builder.add_conditional_edges(
    "intent",
    route_intent,
)

# Recommendation path
builder.add_edge("extract_filters", "check_missing")

# Missing information routing
builder.add_conditional_edges(
    "check_missing",
    route_missing_info,
)
builder.add_edge(

    "search_products",

    "recommendation"

)

# End states
builder.add_edge("chatbot", END)
builder.add_edge("ask_user", END)
builder.add_edge(

    "recommendation",

    END

)

graph = builder.compile()