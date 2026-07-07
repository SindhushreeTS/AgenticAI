from tools.serpapi_tool import SerpApiTool
from mappers.product_mapper import ProductMapper
from ranking.product_ranker import ProductRanker


class ProductService:

    def __init__(self):

        self.provider = SerpApiTool()

    def search_products(self, filters):

        query = self._build_query(filters)

        results = self.provider.search(query)

        products = ProductMapper.map_products(results)

        ranked = ProductRanker.rank(products, filters)

        return ranked[:3]

    def _build_query(self, filters):

        parts = []

        if filters.get("brand"):
            parts.append(filters["brand"])

        if filters.get("category"):
            parts.append(filters["category"])

        if filters.get("budget"):
            parts.append(f"under ₹{filters['budget']}")

        return " ".join(parts)