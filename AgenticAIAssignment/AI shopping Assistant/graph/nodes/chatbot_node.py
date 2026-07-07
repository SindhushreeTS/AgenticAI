from graph.state import ShoppingState
from models.llm import llm


def chatbot_node(state: ShoppingState):

    user_query = state["user_query"]

    response = llm.invoke(user_query)

    return {
        "response": response.content
    }