def check_missing_info_node(state):

    filters = state["filters"]

    missing = []

    if not filters.get("category"):
        missing.append("category")

    if not filters.get("budget"):
        missing.append("budget")

    return {
        "missing_fields": missing
    }