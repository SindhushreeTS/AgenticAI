from __future__ import annotations

import os
import re
from typing import Any, TypedDict

import requests
from langgraph.graph import END, StateGraph

from backend.tools import ShoppingTools


class AgentState(TypedDict, total=False):
    user_id: str
    user_message: str
    budget: float | None
    intent: str
    response_text: str
    needs_user_choice: bool
    options: list[dict[str, Any]]


def _ask_ollama(base_url: str, model: str, prompt: str) -> str:
    try:
        resp = requests.post(
            f"{base_url}/api/generate",
            json={"model": model, "prompt": prompt, "stream": False},
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()
        return (data.get("response") or "").strip()
    except Exception:
        return ""


class ShoppingAgentOrchestrator:
    def __init__(self, tools: ShoppingTools):
        self.tools = tools
        self.ollama_base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        self.ollama_model = os.getenv("OLLAMA_MODEL", "llama3.1:8b")
        self.graph = self._build_graph()

    def _build_graph(self):
        graph = StateGraph(AgentState)

        graph.add_node("router", self.router_agent)
        graph.add_node("product_discovery", self.product_discovery_agent)
        graph.add_node("deal_selector", self.deal_selector_agent)
        graph.add_node("cart_support", self.cart_support_agent)
        graph.add_node("finalizer", self.finalizer_agent)

        graph.set_entry_point("router")

        graph.add_conditional_edges(
            "router",
            self.route_by_intent,
            {
                "discovery": "product_discovery",
                "selection": "deal_selector",
                "support": "cart_support",
            },
        )
        graph.add_edge("product_discovery", "finalizer")
        graph.add_edge("deal_selector", "finalizer")
        graph.add_edge("cart_support", "finalizer")
        graph.add_edge("finalizer", END)

        return graph.compile()

    def router_agent(self, state: AgentState) -> AgentState:
        msg = state["user_message"].lower()

        if any(k in msg for k in ["track", "order", "cart", "add", "status", "question", "available", "stock"]):
            intent = "support"
        elif any(k in msg for k in ["best", "recommend", "budget", "deal", "discount", "offer", "choose"]):
            intent = "selection"
        else:
            intent = "discovery"

        return {"intent": intent}

    def route_by_intent(self, state: AgentState) -> str:
        intent = state.get("intent", "discovery")
        if intent == "support":
            return "support"
        if intent == "selection":
            return "selection"
        return "discovery"

    def product_discovery_agent(self, state: AgentState) -> AgentState:
        msg = state["user_message"]
        budget = state.get("budget")

        ids = [int(x) for x in re.findall(r"\b\d+\b", msg)]
        if "compare" in msg.lower() and len(ids) >= 2:
            result = self.tools.compare_products(ids)
            if not result["found"]:
                return {
                    "response_text": result["message"],
                    "needs_user_choice": False,
                    "options": [],
                }

            products = result["products"]
            lines = [
                f"- ID {p['id']}: {p['name']} (${p['price']:.2f}) | rating {p['rating']}/5 | discount {p['discount_pct']}%"
                for p in products
            ]
            best = result["best"]
            summary = "\n".join(lines)
            response = (
                f"I compared the requested products:\n{summary}\n\n"
                f"Best pick: ID {best['id']} ({best['name']}) based on ratings, reviews and discount."
            )
            return {
                "response_text": response,
                "needs_user_choice": True,
                "options": products,
            }

        items = self.tools.search_products(query=msg, budget=budget, limit=6)
        if not items:
            return {
                "response_text": "No matching products found. Try a different keyword or increase your budget.",
                "needs_user_choice": False,
                "options": [],
            }

        lines = [
            f"- ID {p['id']}: {p['name']} (${p['price']:.2f}) | rating {p['rating']}/5 | discount {p['discount_pct']}%"
            for p in items
        ]
        response = "Here are products that match your search:\n" + "\n".join(lines)
        return {
            "response_text": response,
            "needs_user_choice": False,
            "options": items,
        }

    def deal_selector_agent(self, state: AgentState) -> AgentState:
        msg = state["user_message"]
        budget = state.get("budget")

        reco = self.tools.recommend_best_product(query=msg, budget=budget)
        if not reco["found"]:
            return {
                "response_text": reco["message"],
                "needs_user_choice": False,
                "options": [],
            }

        best = reco["best"]
        cands = reco["candidates"]
        candidate_lines = [
            f"- ID {p['id']}: {p['name']} (${p['price']:.2f}), rating {p['rating']}/5, discount {p['discount_pct']}%"
            for p in cands
        ]
        response = (
            "I selected the best product based on budget, reviews, offers and discounts.\n"
            f"Top recommendation: ID {best['id']} - {best['name']} (${best['price']:.2f}).\n"
            f"Offer: {best['offer_text']}.\n\n"
            "Alternative options:\n"
            + "\n".join(candidate_lines)
            + "\n\nPlease choose a product ID to continue."
        )
        return {
            "response_text": response,
            "needs_user_choice": True,
            "options": cands,
        }

    def cart_support_agent(self, state: AgentState) -> AgentState:
        msg = state["user_message"]
        msg_lower = msg.lower()
        user_id = state["user_id"]

        order_match = re.search(r"(ord-\d+)", msg_lower)
        if "order" in msg_lower or "track" in msg_lower or order_match:
            order_id = order_match.group(1).upper() if order_match else ""
            if not order_id:
                return {
                    "response_text": "Please share your order ID (example: ORD-1001) to track status.",
                    "needs_user_choice": False,
                    "options": [],
                }

            status = self.tools.track_order_status(order_id=order_id, user_id=user_id)
            if not status["found"]:
                return {
                    "response_text": status["message"],
                    "needs_user_choice": False,
                    "options": [],
                }

            order = status["order"]
            return {
                "response_text": (
                    f"Order {order['order_id']} for {order['product_name']} (qty {order['quantity']}) is currently "
                    f"{order['status']}. Note: {order['tracking_note']}"
                ),
                "needs_user_choice": False,
                "options": [],
            }

        add_match = re.search(r"add\s+(?:product\s+)?(\d+)(?:\s+(?:qty|quantity)\s*(\d+))?", msg_lower)
        if "add" in msg_lower and add_match:
            product_id = int(add_match.group(1))
            quantity = int(add_match.group(2)) if add_match.group(2) else 1
            success, text, order_id = self.tools.add_to_cart(user_id=user_id, product_id=product_id, quantity=quantity)
            if success:
                cart = self.tools.get_cart(user_id)
                total = sum(float(i["line_total"]) for i in cart)
                text = f"{text} Cart total is now ${total:.2f}."
                if order_id:
                    text = f"{text} Your order ID is {order_id}."
            return {
                "response_text": text,
                "needs_user_choice": False,
                "options": [],
            }

        q_match = re.search(r"product\s+(\d+)", msg_lower)
        if q_match:
            product_id = int(q_match.group(1))
            answer = self.tools.answer_product_question(product_id=product_id, question=msg)
            return {
                "response_text": answer,
                "needs_user_choice": False,
                "options": [],
            }

        return {
            "response_text": (
                "I can help with cart, product questions, and order tracking. "
                "Examples: 'Add product 1 quantity 2', 'Track ORD-1001', 'Tell me about product 2 discount'."
            ),
            "needs_user_choice": False,
            "options": [],
        }

    def finalizer_agent(self, state: AgentState) -> AgentState:
        base_response = state.get("response_text", "I could not process your request.")

        prompt = (
            "You are a shopping assistant. Rewrite the response in a helpful, concise, and friendly tone "
            "without changing facts or IDs.\n\n"
            f"Response:\n{base_response}"
        )
        refined = _ask_ollama(self.ollama_base_url, self.ollama_model, prompt)

        if refined:
            return {"response_text": refined}
        return {"response_text": base_response}

    def handle(self, user_id: str, message: str, budget: float | None = None) -> dict[str, Any]:
        state: AgentState = {
            "user_id": user_id,
            "user_message": message,
            "budget": budget,
        }
        out = self.graph.invoke(state)
        return {
            "intent": out.get("intent", "unknown"),
            "response": out.get("response_text", ""),
            "needs_user_choice": out.get("needs_user_choice", False),
            "options": out.get("options", []),
        }
