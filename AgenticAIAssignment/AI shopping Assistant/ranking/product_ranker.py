from ranking.scoring import ProductScorer


class ProductRanker:

    @staticmethod
    def rank(products, filters):

        ranked = sorted(

            products,

            key=lambda product: ProductScorer.score(
                product,
                filters
            ),

            reverse=True

        )

        return ranked