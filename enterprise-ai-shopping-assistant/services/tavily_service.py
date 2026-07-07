from tavily import TavilyClient

from config import TAVILY_API_KEY

client = TavilyClient(
    api_key=TAVILY_API_KEY
)


def search_products(query: str):

    search_query = f"""
{query}

Search products from

amazon.in

flipkart.com

croma.com

reliancedigital.in

vijaysales.com

Return shopping products.
"""

    result = client.search(
        query=search_query,
        search_depth="advanced",
        max_results=10,
        include_answer=True,
        include_raw_content=False
    )

    return result