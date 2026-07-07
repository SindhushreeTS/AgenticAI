from schemas.product import Product


class ProductMapper:

    @staticmethod
    def from_serpapi(result: dict) -> Product:

        return Product(

            title=result.get("title", ""),

            price=result.get("price"),

            rating=result.get("rating"),

            reviews=result.get("reviews"),

            source=result.get("source"),

            link=result.get("link"),

            thumbnail=result.get("thumbnail")

        )

    @staticmethod
    def map_products(results: dict) -> list[Product]:

        shopping_results = results.get("shopping_results", [])

        return [

            ProductMapper.from_serpapi(item)

            for item in shopping_results

        ]