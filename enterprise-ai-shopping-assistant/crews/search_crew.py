from crewai import Agent, Crew, Task, Process
from llm_provider import llm
from config import MODEL_NAME, OLLAMA_BASE_URL
from tools import search_tool

search_agent = Agent(
    role="Shopping Search Expert",
    goal="Search products from multiple ecommerce providers.",
    backstory="""
You are an ecommerce assistant.

IMPORTANT RULES:
- Call the search_products tool ONLY ONCE.
- After receiving the tool result, DO NOT call the tool again.
- Summarize the products in a markdown table.
- Finish immediately after summarizing.
""",
    llm=llm,
    tools=[search_tool],
    verbose=True
    # max_iter=1,          # <-- IMPORTANT
)


def create_search_crew(product: str):

        task = Task(
            description=f"""
    Search for the product: {product}

    IMPORTANT:
    - Call the search_products tool EXACTLY ONCE.
    - Do NOT call the tool repeatedly.
    - After receiving the tool output, stop calling tools.

    Create a markdown table with the following columns:

    | Website | Product | Price | Rating | Delivery |

    Finally, write a one-paragraph summary.
    """,
            expected_output="""
    A markdown table containing all products followed by a short summary.
    """,
            agent=search_agent,
        )

        return Crew(
            agents=[search_agent],
            tasks=[task],
            process=Process.sequential,
            verbose=True,
        )