from crewai import Agent, Crew, Task, Process
from llm_provider import llm
from config import MODEL_NAME, OLLAMA_BASE_URL
from tools import purchase_tool



purchase_agent = Agent(
    role="Purchase Verification Specialist",

    goal="Verify if customer already purchased the product.",

    backstory="""
You work with the company's purchase database.

Always answer using purchase history.
Never make assumptions.
""",

    llm=llm,

    tools=[purchase_tool],

    verbose=True,
)


def create_purchase_crew(product: str):

    task = Task(

        description=f"""
Check whether customer has already purchased

{product}

If purchased,

return

Website

Price

Purchase Date

Otherwise return

No Purchase Found
""",

        expected_output="Purchase history.",

        agent=purchase_agent,

    )

    return Crew(

        agents=[purchase_agent],

        tasks=[task],

        process=Process.sequential,

        verbose=True,

    )