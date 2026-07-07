from crews.search_crew import create_search_crew
from memory.conversation_memory import save


def search_products(session_id: str, query: str):

    print("=" * 60)
    print("Search Service Started")

    crew = create_search_crew(query)

    print("Crew Created")

    print("About to call kickoff...")

    result = crew.kickoff()

    print("Kickoff Finished")

    save(session_id, "last_search", query)
    save(session_id, "last_search_result", str(result))

    return result