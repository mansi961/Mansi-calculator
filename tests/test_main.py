"""
tests/test_main.py
Integration tests for the FastAPI Calculator API endpoints.
Uses FastAPI's TestClient to send real HTTP requests to the app
in-memory, without needing a running server.
"""
from fastapi.testclient import TestClient
from main import app
client = TestClient(app)
def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    assert "FastAPI Calculator" in response.text
def test_add_endpoint():
    response = client.post("/add", json={"a": 2, "b": 3})
    assert response.status_code == 200
    assert response.json() == {"result": 5}
def test_subtract_endpoint():
    response = client.post("/subtract", json={"a": 10, "b": 4})
    assert response.status_code == 200
    assert response.json() == {"result": 6}
def test_multiply_endpoint():
    response = client.post("/multiply", json={"a": 3, "b": 5})
    assert response.status_code == 200
    assert response.json() == {"result": 15}
def test_divide_endpoint():
    response = client.post("/divide", json={"a": 20, "b": 4})
    assert response.status_code == 200
    assert response.json() == {"result": 5}
def test_divide_by_zero_returns_400():
    response = client.post("/divide", json={"a": 10, "b": 0})
    assert response.status_code == 400
    assert response.json() == {"error": "Cannot divide by zero"}
def test_add_missing_field_returns_422():
    response = client.post("/add", json={"a": 5})
    assert response.status_code == 422
