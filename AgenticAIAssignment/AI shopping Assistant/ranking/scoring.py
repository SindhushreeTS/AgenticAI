# ranking/scoring.py

from schemas.product import Product


class ProductScorer:

    @staticmethod
    def score(product: Product, filters: dict) -> float:

        score = 0

        # -----------------------------
        # Budget
        # -----------------------------
        budget = filters.get("budget")

        if budget and product.price:
            try:
                price = int(
                    product.price.replace("₹", "")
                                 .replace(",", "")
                                 .strip()
                )

                if price <= budget:
                    score += 40

                else:
                    score -= 20

            except Exception:
                pass

        # -----------------------------
        # Rating
        # -----------------------------
        if product.rating:
            score += product.rating * 10

        # -----------------------------
        # Brand Preference
        # -----------------------------
        brand = filters.get("brand")

        if brand:

            if brand.lower() in product.title.lower():
                score += 30

        # -----------------------------
        # Reviews
        # -----------------------------
        if product.reviews:

            try:

                score += min(product.reviews / 100, 20)

            except Exception:
                pass

        return score