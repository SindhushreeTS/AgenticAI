from __future__ import annotations

from typing import Any, Optional

from backend import db


class ShoppingTools:
    def __init__(self, conn):
        self.conn = conn

    def search_products(self, query: str, budget: Optional[float] = None, limit: int = 10) -> list[dict[str, Any]]:
        return db.search_products(self.conn, query=query, budget=budget, limit=limit)

    def compare_products(self, product_ids: list[int]) -> dict[str, Any]:
        products = db.get_products_by_ids(self.conn, product_ids)
        if not products:
            return {"found": False, "message": "No matching products found for comparison.", "products": []}

        ranked = sorted(products, key=self._score_product, reverse=True)
        return {
            "found": True,
            "products": products,
            "best": ranked[0],
            "message": f"Compared {len(products)} product(s).",
        }

    def recommend_best_product(self, query: str, budget: Optional[float] = None) -> dict[str, Any]:
        candidates = db.search_products(self.conn, query=query, budget=budget, limit=20)
        if not candidates:
            return {"found": False, "message": "No products matched your request.", "best": None, "candidates": []}

        ranked = sorted(candidates, key=lambda p: self._score_product(p, budget), reverse=True)
        return {
            "found": True,
            "best": ranked[0],
            "candidates": ranked[:5],
            "message": "Recommended the top product using budget, reviews, offers and discounts.",
        }

    def add_to_cart(self, user_id: str, product_id: int, quantity: int = 1) -> tuple[bool, str, str]:
        return db.add_to_cart(self.conn, user_id, product_id, quantity)

    def get_cart(self, user_id: str) -> list[dict[str, Any]]:
        return db.get_cart(self.conn, user_id)

    def answer_product_question(self, product_id: int, question: str) -> str:
        products = db.get_products_by_ids(self.conn, [product_id])
        if not products:
            return "I could not find that product. Please share a valid product ID."

        p = products[0]
        q = question.lower()
        if "price" in q:
            return f"{p['name']} is priced at ${p['price']:.2f}."
        if "discount" in q or "offer" in q:
            return f"{p['name']} has {p['discount_pct']}% discount. Offer: {p['offer_text']}."
        if "review" in q or "rating" in q:
            return f"{p['name']} is rated {p['rating']}/5 from {p['reviews_count']} reviews."
        if "stock" in q or "available" in q:
            return f"{p['name']} currently has {p['stock']} unit(s) in stock."

        return (
            f"{p['name']} details: category {p['category']}, price ${p['price']:.2f}, "
            f"rating {p['rating']}/5, discount {p['discount_pct']}%, offer: {p['offer_text']}."
        )

    def track_order_status(self, order_id: str, user_id: Optional[str] = None) -> dict[str, Any]:
        order = db.get_order_status(self.conn, order_id=order_id, user_id=user_id)
        if not order:
            return {"found": False, "message": "Order not found."}
        return {"found": True, "message": "Order found.", "order": order}

    @staticmethod
    def _score_product(product: dict[str, Any], budget: Optional[float] = None) -> float:
        rating_score = (float(product["rating"]) / 5.0) * 0.45
        reviews_score = min(float(product["reviews_count"]) / 20000.0, 1.0) * 0.15
        discount_score = min(float(product["discount_pct"]) / 100.0, 1.0) * 0.20
        offer_bonus = 0.10 if product.get("offer_text") else 0.0

        budget_fit = 0.10
        if budget and budget > 0:
            price = float(product["price"])
            if price <= budget:
                budget_fit = 0.10 + (1.0 - (budget - price) / budget) * 0.10
            else:
                budget_fit = max(0.0, 0.10 - (price - budget) / budget * 0.20)

        return rating_score + reviews_score + discount_score + offer_bonus + budget_fit
