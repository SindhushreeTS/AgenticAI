from pydantic import BaseModel
from typing import Optional


class Product(BaseModel):

    title: str

    price: Optional[str] = None

    rating: Optional[float] = None

    reviews: Optional[int] = None

    source: Optional[str] = None

    link: Optional[str] = None

    thumbnail: Optional[str] = None