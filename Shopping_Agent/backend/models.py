from typing import Any, Optional

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    user_id: str = Field(default="guest")
    message: str
    budget: Optional[float] = None


class ChatResponse(BaseModel):
    response: str
    intent: str
    needs_user_choice: bool = False
    options: list[dict[str, Any]] = Field(default_factory=list)


class ProductSearchResponse(BaseModel):
    items: list[dict[str, Any]]


class CartAddRequest(BaseModel):
    user_id: str = Field(default="guest")
    product_id: int
    quantity: int = Field(default=1, ge=1)


class CartAddResponse(BaseModel):
    success: bool
    message: str
    order_id: Optional[str] = None


class OrderStatusResponse(BaseModel):
    found: bool
    data: Optional[dict[str, Any]] = None
    message: str
