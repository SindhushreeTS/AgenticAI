import json

#from graph.prompts import FILTER_EXTRACTION_PROMPT
from graph.state import ShoppingState
from models.llm import llm

def extract_filters_node(state):

    prompt = f"""
Extract shopping filters.

Return ONLY JSON.

Fields:

category

brand

budget

color

User:

{state["user_query"]}
"""

    response = llm.invoke(prompt)

    filters = json.loads(response.content)

    return {
        "filters": filters
    }