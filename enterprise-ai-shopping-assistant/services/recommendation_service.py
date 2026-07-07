from memory.conversation_memory import (
    load,
    save,
)

from crews.recommendation_crew import create_recommendation_crew

from tools import search_tool


def recommend_product(session_id: str, query: str):
    """
    Recommend best product.
    """

    # Previous search
    previous_search = load(
        session_id,
        "last_search"
    )

    # Previous products
    products = load(
        session_id,
        "last_products"
    )

    # Follow-up question
    if previous_search:
        query = previous_search

    # No cached products
    if products is None:

        products = search_tool.run(
            query=query
        )

        save(
            session_id,
            "last_products",
            products
        )

    crew = create_recommendation_crew(
        products
    )

    result = crew.kickoff()

    save(
        session_id,
        "last_recommendation",
        str(result)
    )

    return result