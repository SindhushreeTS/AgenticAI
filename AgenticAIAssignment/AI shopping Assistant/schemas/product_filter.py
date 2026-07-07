# schemas/product_filter.py

from pydantic import BaseModel
from typing import Optional


class ProductFilter(BaseModel):
    category: Optional[str] = None
    brand: Optional[str] = None
    budget: Optional[int] = None
    color: Optional[str] = None