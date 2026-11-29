from fastapi.testclient import TestClient

from main import app


client = TestClient(app)


def test_general_endpoints():
    assert client.get("/").json() == {"message": "Welcome to NaijaChop API"}
    assert client.get("/health").json() == {"status": "ok"}


def test_meal_crud_and_filters():
    created = client.post("/meals", json={
        "name": "Egusi Soup",
        "description": "Melon seed soup",
        "price": 3000,
        "category": "local",
        "is_available": True,
    })
    assert created.status_code == 201
    meal = created.json()
    meal_id = meal["id"]

    assert client.get(f"/meals/{meal_id}").status_code == 200
    assert client.get("/meals", params={"search": "egusi"}).json()
    assert client.get("/meals", params={"category": "LOCAL"}).json()
    assert client.get("/meals", params={"is_available": "true"}).json()

    updated = client.put(f"/meals/{meal_id}", json={"price": 3200})
    assert updated.status_code == 200
    assert updated.json()["price"] == 3200

    assert client.delete(f"/meals/{meal_id}").status_code == 204
    assert client.get(f"/meals/{meal_id}").status_code == 404


def test_order_creation_calculates_total_and_filters():
    payload = {
        "customer": {
            "name": "Ada Okafor",
            "email": "ada@example.com",
            "phone": "08000000000",
        },
        "delivery_address": {
            "street": "10 Marina",
            "city": "Lagos",
            "state": "Lagos",
        },
        "items": [{"meal_id": 1, "quantity": 2}],
        "payment_method": "cash",
    }
    created = client.post("/orders", json=payload)
    assert created.status_code == 201
    order = created.json()
    assert order["total_amount"] == 5000
    assert order["status"] == "pending"

    assert client.get("/orders", params={"status": "pending"}).json()
    assert client.get("/orders", params={"customer_email": "ada@example.com"}).json()
    assert client.get(f"/orders/{order['order_id']}").status_code == 200

    cancelled = client.delete(f"/orders/{order['order_id']}")
    assert cancelled.status_code == 200
    assert cancelled.json()["status"] == "cancelled"


def test_unavailable_and_missing_meals_are_rejected():
    unavailable = client.post("/meals", json={
        "name": "Test Meal",
        "description": "Temporary unavailable meal",
        "price": 1000,
        "category": "snacks",
        "is_available": False,
    }).json()

    payload = {
        "customer": {"name": "Bola", "email": "bola@example.com", "phone": "123"},
        "delivery_address": {"street": "1 Road", "city": "Abuja", "state": "FCT"},
        "items": [{"meal_id": unavailable["id"], "quantity": 1}],
        "payment_method": "bank transfer",
    }
    unavailable_response = client.post("/orders", json=payload)
    assert unavailable_response.status_code == 400
    assert "unavailable" in unavailable_response.json()["detail"].lower()

    payload["items"] = [{"meal_id": 999999, "quantity": 1}]
    missing_response = client.post("/orders", json=payload)
    assert missing_response.status_code == 404
