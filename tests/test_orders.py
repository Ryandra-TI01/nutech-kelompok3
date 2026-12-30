from fastapi.testclient import TestClient


def _create_product(client: TestClient, name: str, price: float, stock: int) -> int:
    response = client.post(
        "/api/v1/products",
        json={
            "name": name,
            "description": "Test item",
            "category": "Electronics",
            "price": price,
            "stock": stock,
        },
    )
    assert response.status_code == 201
    return int(response.json()["id"])


def test_create_and_read_order_reduces_stock(client: TestClient) -> None:
    product_id = _create_product(client, name="USB-C Hub", price=100000.0, stock=10)

    order_resp = client.post(
        "/api/v1/orders",
        json={
            "customer_name": "Budi Santoso",
            "customer_email": "Budi@Example.com",
            "items": [{"product_id": product_id, "quantity": 3}],
        },
    )
    assert order_resp.status_code == 201
    order = order_resp.json()
    assert order["status"] == "confirmed"
    assert order["customer_email"] == "budi@example.com"
    assert order["total_amount"] == 300000.0
    assert len(order["items"]) == 1

    product_resp = client.get(f"/api/v1/products/{product_id}")
    assert product_resp.status_code == 200
    assert product_resp.json()["stock"] == 7

    list_resp = client.get("/api/v1/orders")
    assert list_resp.status_code == 200
    assert len(list_resp.json()) == 1

    detail_resp = client.get(f"/api/v1/orders/{order['id']}")
    assert detail_resp.status_code == 200
    assert detail_resp.json()["id"] == order["id"]


def test_create_order_insufficient_stock_returns_400(client: TestClient) -> None:
    product_id = _create_product(client, name="Webcam HD", price=350000.0, stock=2)

    resp = client.post(
        "/api/v1/orders",
        json={
            "customer_name": "Siti Aminah",
            "customer_email": "siti@example.com",
            "items": [{"product_id": product_id, "quantity": 5}],
        },
    )
    assert resp.status_code == 400
    assert client.get(f"/api/v1/products/{product_id}").json()["stock"] == 2


def test_create_order_rollback_keeps_stock_intact(client: TestClient) -> None:
    product_a = _create_product(client, name="Keyboard", price=200000.0, stock=5)
    product_b = _create_product(client, name="Monitor", price=1500000.0, stock=1)

    resp = client.post(
        "/api/v1/orders",
        json={
            "customer_name": "Andi Wijaya",
            "customer_email": "andi@example.com",
            "items": [
                {"product_id": product_a, "quantity": 2},
                {"product_id": product_b, "quantity": 3},
            ],
        },
    )
    assert resp.status_code == 400
    assert client.get(f"/api/v1/products/{product_a}").json()["stock"] == 5
    assert client.get(f"/api/v1/products/{product_b}").json()["stock"] == 1


def test_create_order_missing_product_returns_404(client: TestClient) -> None:
    resp = client.post(
        "/api/v1/orders",
        json={
            "customer_name": "Rina",
            "customer_email": "rina@example.com",
            "items": [{"product_id": 999, "quantity": 1}],
        },
    )
    assert resp.status_code == 404


def test_get_order_not_found_returns_404(client: TestClient) -> None:
    assert client.get("/api/v1/orders/999").status_code == 404


def test_create_order_invalid_email_returns_422(client: TestClient) -> None:
    product_id = _create_product(client, name="Charger", price=120000.0, stock=5)
    resp = client.post(
        "/api/v1/orders",
        json={
            "customer_name": "Tono",
            "customer_email": "bukan-email",
            "items": [{"product_id": product_id, "quantity": 1}],
        },
    )
    assert resp.status_code == 422
