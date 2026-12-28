from fastapi.testclient import TestClient


def _sample_product(**overrides: object) -> dict[str, object]:
    payload: dict[str, object] = {
        "name": "Mechanical Keyboard",
        "description": "Wireless tactile keyboard",
        "category": "Electronics",
        "price": 750000.0,
        "stock": 10,
    }
    payload.update(overrides)
    return payload


def test_product_crud_lifecycle(client: TestClient) -> None:
    create_resp = client.post("/api/v1/products", json=_sample_product())
    assert create_resp.status_code == 201
    created = create_resp.json()
    product_id = created["id"]
    assert created["name"] == "Mechanical Keyboard"
    assert created["stock"] == 10

    list_resp = client.get("/api/v1/products")
    assert list_resp.status_code == 200
    assert len(list_resp.json()) == 1

    get_resp = client.get(f"/api/v1/products/{product_id}")
    assert get_resp.status_code == 200
    assert get_resp.json()["id"] == product_id

    update_resp = client.put(
        f"/api/v1/products/{product_id}",
        json={"price": 799000.0, "stock": 15},
    )
    assert update_resp.status_code == 200
    assert update_resp.json()["price"] == 799000.0
    assert update_resp.json()["stock"] == 15

    delete_resp = client.delete(f"/api/v1/products/{product_id}")
    assert delete_resp.status_code == 204

    missing_resp = client.get(f"/api/v1/products/{product_id}")
    assert missing_resp.status_code == 404


def test_filter_products_by_category_and_search(client: TestClient) -> None:
    client.post(
        "/api/v1/products",
        json=_sample_product(name="Gaming Mouse", category="Electronics", price=250000.0),
    )
    client.post(
        "/api/v1/products",
        json=_sample_product(name="Laptop Sleeve", category="Accessories", price=150000.0),
    )
    client.post(
        "/api/v1/products",
        json=_sample_product(name="Mouse Pad", category="Accessories", price=75000.0),
    )

    by_category = client.get("/api/v1/products", params={"category": "electronics"})
    assert by_category.status_code == 200
    assert [p["name"] for p in by_category.json()] == ["Gaming Mouse"]

    by_search = client.get("/api/v1/products", params={"search": "mouse"})
    assert by_search.status_code == 200
    assert [p["name"] for p in by_search.json()] == ["Gaming Mouse", "Mouse Pad"]

    combined = client.get(
        "/api/v1/products",
        params={"category": "accessories", "search": "mouse"},
    )
    assert combined.status_code == 200
    assert [p["name"] for p in combined.json()] == ["Mouse Pad"]


def test_product_not_found_errors(client: TestClient) -> None:
    assert client.get("/api/v1/products/999").status_code == 404
    assert client.put("/api/v1/products/999", json={"stock": 5}).status_code == 404
    assert client.delete("/api/v1/products/999").status_code == 404


def test_update_product_bad_request(client: TestClient) -> None:
    product_id = client.post("/api/v1/products", json=_sample_product()).json()["id"]

    empty_resp = client.put(f"/api/v1/products/{product_id}", json={})
    assert empty_resp.status_code == 400

    blank_resp = client.put(f"/api/v1/products/{product_id}", json={"name": "   "})
    assert blank_resp.status_code == 400

    null_resp = client.put(f"/api/v1/products/{product_id}", json={"price": None})
    assert null_resp.status_code == 400


def test_create_product_validation_error(client: TestClient) -> None:
    bad_price = client.post("/api/v1/products", json=_sample_product(price=0))
    assert bad_price.status_code == 422

    bad_stock = client.post("/api/v1/products", json=_sample_product(stock=-1))
    assert bad_stock.status_code == 422
