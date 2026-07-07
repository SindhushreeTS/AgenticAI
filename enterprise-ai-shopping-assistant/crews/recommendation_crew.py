from crewai import Agent, Crew, Task, Process
from llm_provider import llm
from config import MODEL_NAME, OLLAMA_BASE_URL
from tools import recommendation_tool

recommendation_agent = Agent(
    role="Senior Shopping Advisor",
    goal="Recommend the best product from search results.",
    backstory="""
You are an experienced shopping advisor.

Always recommend the best product based on:

1. Lowest Price
2. Rating
3. Delivery
4. Website Trust

If two products are almost identical,
recommend the cheaper one.
""",
    llm=llm,
    tools=[recommendation_tool],
    verbose=True,
)


def create_recommendation_crew(products: list):

    task = Task(
        description=f"""
Analyze the following products:

{products}

Use the recommendation tool.

Then explain:

1. Best Product
2. Why it is best
3. Price comparison
4. Rating comparison
5. Delivery comparison

Respond in Markdown.
""",
        expected_output="""
Detailed recommendation with reasoning.
""",
        agent=recommendation_agent,
    )

    return Crew(
        agents=[recommendation_agent],
        tasks=[task],
        process=Process.sequential,
        verbose=True,
    )