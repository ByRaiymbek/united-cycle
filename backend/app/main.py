from contextlib import asynccontextmanager
from pathlib import Path
from typing import List, Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from . import data, db
from .models import (
    BikeProduct,
    ClubEvent,
    EnquiryCreate,
    EnquiryResponse,
    EquipmentItem,
    NewsArticle,
    OrderCreate,
    OrderResponse,
    TimelineMilestone,
)

BASE_DIR = Path(__file__).resolve().parent.parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"
ASSETS_DIR = FRONTEND_DIR / "assets"


@asynccontextmanager
async def lifespan(_: FastAPI):
    db.init_db()
    yield


app = FastAPI(
    title="UCC / UNITED CYCLE GmbH Portfolio API",
    description="FastAPI backend powering the UCC / UNITED CYCLE cycling brand showcase, catalog, search, enquiries, and demo checkout.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "service": "ucc-united-cycle-api",
        "company": "UCC / UNITED CYCLE GmbH",
        "registration": "HRB 248910 Amtsgericht München",
    }


@app.get("/api/products", response_model=List[BikeProduct])
def get_products(
    category: Optional[str] = Query(default=None, description="Filter by category slug: mountain, road, gravel"),
    q: Optional[str] = Query(default=None, description="Search query"),
):
    results = data.PRODUCTS
    if category and category.lower() != "all":
        results = [p for p in results if p["category_slug"].lower() == category.lower()]
    if q:
        term = q.strip().lower()
        results = [
            p
            for p in results
            if term in p["name"].lower()
            or term in p["category"].lower()
            or term in p["tagline"].lower()
        ]
    return results


@app.get("/api/products/{slug}", response_model=BikeProduct)
def get_product(slug: str):
    for p in data.PRODUCTS:
        if p["slug"] == slug:
            return p
    raise HTTPException(status_code=404, detail="Product not found")


@app.get("/api/equipment", response_model=List[EquipmentItem])
def get_equipment():
    return data.EQUIPMENT


@app.get("/api/news", response_model=List[NewsArticle])
def get_news():
    return data.NEWS_ARTICLES


@app.get("/api/news/{slug}", response_model=NewsArticle)
def get_news_article(slug: str):
    for article in data.NEWS_ARTICLES:
        if article["slug"] == slug:
            return article
    raise HTTPException(status_code=404, detail="Article not found")


@app.get("/api/timeline", response_model=List[TimelineMilestone])
def get_timeline():
    return data.TIMELINE_MILESTONES


@app.get("/api/events", response_model=List[ClubEvent])
def get_events():
    return data.CLUB_EVENTS


@app.get("/api/hubs")
def get_hubs():
    return data.GERMAN_HUBS


@app.get("/api/search")
def search_all(q: str = Query(default="", max_length=120)):
    term = q.strip().lower()
    if not term:
        return {
            "query": q,
            "products": data.PRODUCTS,
            "equipment": data.EQUIPMENT,
            "news": data.NEWS_ARTICLES,
            "events": data.CLUB_EVENTS,
        }
    return {
        "query": q,
        "products": [
            p
            for p in data.PRODUCTS
            if term in p["name"].lower() or term in p["category"].lower() or term in p["tagline"].lower()
        ],
        "equipment": [
            e
            for e in data.EQUIPMENT
            if term in e["name"].lower() or term in e["subtitle"].lower()
        ],
        "news": [
            n
            for n in data.NEWS_ARTICLES
            if term in n["title"].lower() or term in n["lead_body"].lower()
        ],
        "events": [
            ev
            for ev in data.CLUB_EVENTS
            if term in ev["title"].lower() or term in ev["summary"].lower()
        ],
    }


@app.post("/api/enquiries", response_model=EnquiryResponse, status_code=201)
def submit_enquiry(payload: EnquiryCreate):
    return db.create_enquiry(
        topic=payload.topic,
        name=payload.name,
        email=payload.email,
        city_country=payload.city_country,
        message=payload.message,
    )


@app.get("/api/enquiries", response_model=List[EnquiryResponse])
def get_enquiries():
    return db.list_enquiries()


@app.post("/api/orders", response_model=OrderResponse, status_code=201)
def submit_order(payload: OrderCreate):
    if not payload.items:
        raise HTTPException(status_code=422, detail='Order must include at least one item')
    items_dicts = [item.model_dump() if hasattr(item, 'model_dump') else item.dict() for item in payload.items]
    return db.create_order(
        full_name=payload.full_name,
        email=payload.email,
        delivery_method=payload.delivery_method,
        dealer_hub=payload.dealer_hub,
        items=items_dicts,
    )


@app.get("/api/orders", response_model=List[OrderResponse])
def get_orders():
    return db.list_orders()


@app.get("/api/orders/{reference}", response_model=OrderResponse)
def get_order_by_reference(reference: str):
    order = db.get_order(reference)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


if ASSETS_DIR.exists():
    app.mount("/assets", StaticFiles(directory=str(ASSETS_DIR)), name="assets")


@app.get("/")
def serve_frontend():
    index_path = FRONTEND_DIR / "index.html"
    if index_path.exists():
        return FileResponse(str(index_path))
    return {"message": "UCC / UNITED CYCLE FastAPI Backend is running. Open /docs for Swagger UI."}
