def ask_user_node(state):

    fields = ", ".join(state["missing_fields"])

    return {
        "response": f"Could you tell me your {fields}?"
    }