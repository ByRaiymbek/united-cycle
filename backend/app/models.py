from typing import List, Optional
from pydantic import BaseModel, Field


class BikeProduct(BaseModel):
    id: str
    slug: str
    name: str
    category: str
    category_slug: str
    price_eur: float
    badge: Optional[str] = None
    tagline: str
    description: str
    image: str
    colors: List[str]
    sizes: List[str]
    specs: dict


class EquipmentItem(BaseModel):
    id: str
    slug: str
    name: str
    subtitle: str
    description: str
    image: str


class NewsArticle(BaseModel):
    id: str
    slug: str
    date: str
    tag: str
    title: str
    summary: str
    lead_heading: str
    lead_body: str
    secondary_heading: str
    secondary_body: str
    image: str


class TimelineMilestone(BaseModel):
    year: int
    title: str
    description: str
    image: str


class ClubEvent(BaseModel):
    id: str
    title: str
    summary: str
    location: str
    distance: str
    image: str


class EnquiryCreate(BaseModel):
    topic: str = Field(..., min_length=2, max_length=120)
    name: str = Field(..., min_length=2, max_length=120)
    email: str = Field(..., min_length=5, max_length=160)
    city_country: str = Field(..., min_length=2, max_length=120)
    message: str = Field(..., min_length=5, max_length=2000)


class EnquiryResponse(EnquiryCreate):
    id: int
    reference: str
    status: str
    created_at: str


class OrderItem(BaseModel):
    product_slug: str
    product_name: str
    color: str
    size: str
    quantity: int = Field(..., ge=1, le=20)
    unit_price_eur: float = Field(..., gt=0)


class OrderCreate(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=120)
    email: str = Field(..., min_length=5, max_length=160)
    delivery_method: str = Field(default="Dealer collection", max_length=80)
    dealer_hub: str = Field(default="Munich (HQ)", max_length=120)
    items: List[OrderItem]


class OrderResponse(BaseModel):
    id: int
    reference: str
    full_name: str
    email: str
    delivery_method: str
    dealer_hub: str
    items: List[OrderItem]
    subtotal_eur: float
    shipping_eur: float
    total_eur: float
    status: str
    created_at: str
