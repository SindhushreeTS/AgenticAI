from crewai.tools import BaseTool
from pydantic import BaseModel, Field
from typing import Type
from services.tavily_service import search_products
from database import purchased


# -------------------------------------------------
# Search Tool
# -------------------------------------------------

class SearchInput(BaseModel):
    query: str


class SearchTool(BaseTool):

    name: str = "search_products"

    description: str = (
        "Search products from ecommerce websites in India."
    )

    args_schema: Type[BaseModel] = SearchInput

    def _run(self, query: str):

        response = search_products(query)

        products = []

        for item in response.get("results", []):

            url = item.get("url", "")

            website = "Other"

            if "amazon.in" in url:
                website = "Amazon"

            elif "flipkart.com" in url:
                website = "Flipkart"

            elif "croma.com" in url:
                website = "Croma"

            elif "reliancedigital.in" in url:
                website = "Reliance Digital"

            elif "vijaysales.com" in url:
                website = "Vijay Sales"

            products.append(
                {
                    "website": website,
                    "title": item.get("title", ""),
                    "description": item.get("content", ""),
                    "url": url,
                }
            )

        return products
    

# -------------------------------------------------
# Purchase Tool
# -------------------------------------------------

class PurchaseInput(BaseModel):
    product: str


class PurchaseTool(BaseTool):

    name: str = "purchase_history"

    description: str = "Verify purchase history."

    args_schema: Type[BaseModel] = PurchaseInput

    def _run(self, product: str):

        data = purchased(product)

        if data is None:

            return "No Purchase Found"

        return {

            "product": data[0],

            "website": data[1],

            "price": data[2],

            "purchase_date": data[3]

        }


# -------------------------------------------------
# Recommendation Tool
# -------------------------------------------------

class RecommendationInput(BaseModel):

    products: list


class RecommendationTool(BaseTool):

    name: str = "recommend"

    description: str = "Recommend best product."

    args_schema: Type[BaseModel] = RecommendationInput

    def _run(self, products: list):

        if not products:
            return {
                "best": None,
                "comparison": []
            }

        ordered = sorted(
            products,
            key=lambda x: (
                x["price"],
                -x["rating"]
            )
        )

        return {
            "best": ordered[0],
            "comparison": ordered
        }


# -------------------------------------------------
# Export Objects
# -------------------------------------------------

search_tool = SearchTool()

purchase_tool = PurchaseTool()

recommendation_tool = RecommendationTool()