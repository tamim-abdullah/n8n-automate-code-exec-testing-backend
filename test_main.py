from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_get_item_by_id():
    # This should fail because the code uses index-based lookup, not ID-based.
    response = client.get("/items/1")
    assert response.status_code == 200
    assert response.json()["name"] == "Mechanical Keyboard"

def test_create_multiple_items():
    # This will reveal the duplicate ID bug.
    client.post("/items", json={"name": "Monitor", "price": 300, "stock": 5})
    client.post("/items", json={"name": "Desk", "price": 500, "stock": 2})
    
    response = client.get("/items")
    ids = [item["id"] for item in response.json()]
    assert len(set(ids)) == len(ids), "Duplicate IDs found!"

def test_update_stock():
    # This will reveal the "reset to 0" bug.
    client.put("/items/1", json={"name": "Mechanical Keyboard", "price": 150.0, "stock": 99})
    response = client.get("/items/1")
    assert response.json()["stock"] == 99