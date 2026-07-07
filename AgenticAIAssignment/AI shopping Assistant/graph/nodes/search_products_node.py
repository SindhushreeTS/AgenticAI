from graph.state import ShoppingState
from services.product_service import ProductService

service = ProductService()


def search_products_node(state: ShoppingState):

    filters = state["filters"]

    products = service.search_products(filters)

    if not products:
        return {
            "response": "Sorry, I couldn't find any products matching your search.",
            "products": []
        }

    return {
        "products": products
    }