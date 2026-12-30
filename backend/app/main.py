from pathlib import Path

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles

from .catalog import find_relevant_products, get_categories, get_product, load_products
from .config import settings
from .models import AIResponse, ChatRequest, Product, RecommendationRequest
from .rate_limit import ai_limiter
from .services.gemini_service import GeminiService, GeminiUnavailableError

app = FastAPI(title="AI Shop", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

gemini_service = GeminiService()
frontend_dir = Path(__file__).resolve().parents[2] / "frontend"


@app.get("/api/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/products", response_model=list[Product])
async def products() -> list[Product]:
    return load_products()


@app.get("/api/products/{product_id}", response_model=Product)
async def product_detail(product_id: str) -> Product:
    product = get_product(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found.")
    return product


@app.get("/api/categories", response_model=list[str])
async def categories() -> list[str]:
    return get_categories()


@app.post("/api/ai/chat", response_model=AIResponse)
async def chat(payload: ChatRequest, request: Request) -> AIResponse:
    ai_limiter.check(request)
    message = payload.message.strip()
    if not message:
        raise HTTPException(status_code=422, detail="Message cannot be empty.")
    if len(message) > settings.max_input_chars:
        raise HTTPException(status_code=422, detail="Message is too long.")
    relevant = find_relevant_products(message, settings.max_context_products)
    try:
        return await gemini_service.generate(message, relevant)
    except GeminiUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.post("/api/ai/recommend", response_model=AIResponse)
async def recommend(payload: RecommendationRequest, request: Request) -> AIResponse:
    ai_limiter.check(request)
    products = load_products()
    matches = products
    if payload.category:
        matches = [product for product in matches if product.category.lower() == payload.category.lower()]
    if payload.budget is not None:
        matches = [product for product in matches if product.price <= payload.budget]
    if payload.features:
        features = payload.features.lower()
        matches = [
            product
            for product in matches
            if features in (product.name + " " + product.description).lower()
        ]

    if not matches:
        return AIResponse(
            answer="I couldn't find that information in the available product catalogue.",
            product_ids=[],
        )

    query_parts = [
        payload.message or "",
        payload.category or "",
        payload.features or "",
        f"budget {payload.budget}" if payload.budget is not None else "",
    ]
    query = " ".join(part for part in query_parts if part)
    relevant = matches[: settings.max_context_products]
    try:
        return await gemini_service.generate(query or "Recommend a suitable product.", relevant)
    except GeminiUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.get("/favicon.ico", include_in_schema=False)
async def favicon() -> Response:
    return Response(status_code=204)


app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="frontend")
