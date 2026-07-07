from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, Query

from backend import db
from backend.agents import ShoppingAgentOrchestrator
from backend.models import (
    CartAddRequest,
    CartAddResponse,
    ChatRequest,
    ChatResponse,
    OrderStatusResponse,
    ProductSearchResponse,
)
from backend.tools import ShoppingTools


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = PROJECT_ROOT / "data" / "catalog.db"
CSV_PATH = PROJECT_ROOT / "data" / "products.csv"


app = FastAPI(title="Shopping Assistant API", version="1.0.0")


@app.on_event("startup")
def startup() -> None:
    conn = db.get_connection(str(DB_PATH))
    db.init_db(conn, str(CSV_PATH))
    tools = ShoppingTools(conn)
    orchestrator = ShoppingAgentOrchestrator(tools)

    app.state.conn = conn
    app.state.tools = tools
    app.state.orchestrator = orchestrator


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest) -> ChatResponse:
    out = app.state.orchestrator.handle(
        user_id=payload.user_id,
        message=payload.message,
        budget=payload.budget,
    )
    return ChatResponse(
        response=out["response"],
        intent=out["intent"],
        needs_user_choice=out["needs_user_choice"],
        options=out["options"],
    )


@app.get("/products/search", response_model=ProductSearchResponse)
def product_search(
    query: str = Query(default=""),
    budget: float | None = Query(default=None),
    limit: int = Query(default=10, ge=1, le=50),
) -> ProductSearchResponse:
    items = app.state.tools.search_products(query=query, budget=budget, limit=limit)
    return ProductSearchResponse(items=items)


@app.post("/cart/add", response_model=CartAddResponse)
def cart_add(payload: CartAddRequest) -> CartAddResponse:
    success, message, order_id = app.state.tools.add_to_cart(
        user_id=payload.user_id,
        product_id=payload.product_id,
        quantity=payload.quantity,
    )
    return CartAddResponse(success=success, message=message, order_id=order_id or None)


@app.get("/orders/{order_id}", response_model=OrderStatusResponse)
def order_status(order_id: str, user_id: str | None = Query(default=None)) -> OrderStatusResponse:
    status = app.state.tools.track_order_status(order_id=order_id, user_id=user_id)
    if not status["found"]:
        return OrderStatusResponse(found=False, data=None, message=status["message"])

    return OrderStatusResponse(found=True, data=status["order"], message="Order found")
