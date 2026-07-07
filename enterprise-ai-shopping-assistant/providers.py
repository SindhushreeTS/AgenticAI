from services.tavily_service import search_products


def search_provider(query):

    response = search_products(query)

    products = []

    for item in response["results"]:

        website = ""

        if "amazon" in item["url"]:
            website = "Amazon"

        elif "flipkart" in item["url"]:
            website = "Flipkart"

        elif "croma" in item["url"]:
            website = "Croma"

        elif "reliancedigital" in item["url"]:
            website = "Reliance Digital"

        elif "vijaysales" in item["url"]:
            website = "Vijay Sales"

        products.append(

            {
                "website": website,
                "title": item["title"],
                "description": item.get("content", ""),
                "url": item["url"]
            }

        )

    return products