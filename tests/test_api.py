from fastapi.testclient import TestClient

from backend.app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_products_and_categories():
    products = client.get("/api/products")
    assert products.status_code == 200
    assert len(products.json()) == 8

    categories = client.get("/api/categories")
    assert categories.status_code == 200
    assert "Audio" in categories.json()


def test_product_detail_and_unknown_product():
    found = client.get("/api/products/p-aurora-headphones")
    assert found.status_code == 200
    assert found.json()["name"] == "Aurora Wireless Headphones"

    missing = client.get("/api/products/not-a-product")
    assert missing.status_code == 404


def test_empty_chat_request_is_rejected():
    response = client.post("/api/ai/chat", json={"message": " "})
    assert response.status_code == 422
