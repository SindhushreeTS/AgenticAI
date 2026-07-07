from graph import shopping_graph

session = "user_001"

questions = [
    "Show me iPhone 16",
    "Which one is the best?",
    "Have I purchased Samsung S24?"
]

for question in questions:

    print("=" * 70)
    print(question)

    result = shopping_graph.invoke(
        {
            "session_id": session,
            "query": question
        }
    )

    print(result["response"])