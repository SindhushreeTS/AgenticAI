from crews.purchase_crew import create_purchase_crew

from memory.conversation_memory import (
    save,
)


def verify_purchase(
    session_id: str,
    query: str,
):
    """
    Verify purchase history.
    """

    crew = create_purchase_crew(
        query
    )

    result = crew.kickoff()

    save(
        session_id,
        "last_purchase_query",
        query
    )

    save(
        session_id,
        "last_purchase_result",
        str(result)
    )

    return result