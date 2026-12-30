from typing import Optional

from pydantic import BaseModel, Field


class Product(BaseModel):
    id: str
    name: str
    description: str
    price: float
    category: str
    image: str
    availability: str


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)


class RecommendationRequest(BaseModel):
    category: Optional[str] = Field(default=None, max_length=100)
    budget: Optional[float] = Field(default=None, ge=0)
    features: Optional[str] = Field(default=None, max_length=500)
    message: Optional[str] = Field(default=None, max_length=2000)


class AIResponse(BaseModel):
    answer: str
    product_ids: list[str] = Field(default_factory=list)
    status: str = "success"
