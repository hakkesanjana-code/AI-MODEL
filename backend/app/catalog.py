import json
from pathlib import Path
from typing import Iterable

from .models import Product

DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "products.json"


def load_products() -> list[Product]:
    with DATA_FILE.open("r", encoding="utf-8") as file:
        return [Product.model_validate(item) for item in json.load(file)]


PRODUCTS = load_products()


def get_product(product_id: str) -> Product | None:
    return next((product for product in PRODUCTS if product.id == product_id), None)


def get_categories() -> list[str]:
    return sorted({product.category for product in PRODUCTS})


def find_relevant_products(query: str, limit: int) -> list[Product]:
    terms = {term for term in query.lower().split() if len(term) > 2}
    scored: list[tuple[int, Product]] = []
    for product in PRODUCTS:
        searchable = " ".join(
            [
                product.name,
                product.description,
                product.category,
                product.availability,
            ]
        ).lower()
        score = sum(1 for term in terms if term in searchable)
        scored.append((score, product))
    scored.sort(key=lambda item: (-item[0], item[1].name))
    selected = [product for score, product in scored if score > 0][:limit]
    return selected or PRODUCTS[:limit]


def validate_product_ids(product_ids: Iterable[str]) -> list[str]:
    known = {product.id for product in PRODUCTS}
    return [product_id for product_id in dict.fromkeys(product_ids) if product_id in known]
