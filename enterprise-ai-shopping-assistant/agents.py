from crewai import Agent
from langchain_openai import ChatOpenAI

from config import MODEL_NAME, OPENAI_API_KEY

from tools import (
    search_tool,
    purchase_tool,
    recommendation_tool,
)

llm = ChatOpenAI(
    model=MODEL_NAME,
    api_key=OPENAI_API_KEY,
    temperature=0
)


search_agent = Agent(
    role="Shopping Search Specialist",
    goal="Search products across ecommerce providers.",
    backstory=(
        "You are an ecommerce expert."
    ),
    llm=llm,
    tools=[search_tool],
    verbose=True,
)


recommendation_agent = Agent(
    role="Recommendation Specialist",
    goal="Recommend the best product.",
    backstory=(
        "You compare prices, ratings and delivery."
    ),
    llm=llm,
    tools=[recommendation_tool],
    verbose=True,
)


purchase_agent = Agent(
    role="Purchase Verification Specialist",
    goal="Verify previous purchases.",
    backstory=(
        "You verify purchase history."
    ),
    llm=llm,
    tools=[purchase_tool],
    verbose=True,
)