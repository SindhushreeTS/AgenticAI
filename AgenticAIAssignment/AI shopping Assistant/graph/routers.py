from langgraph.graph import END


def route_intent(state):

    if state["intent"] == "recommendation":

        return "extract_filters"

    return "chatbot"


def route_missing_info(state):

    if state["missing_fields"]:

        return "ask_user"

    return "search_products"