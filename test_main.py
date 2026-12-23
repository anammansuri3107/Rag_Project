
import pytest
from fastapi.testclient import TestClient
from main import app

@pytest.fixture
def client():
    return TestClient(app)


# Test 1: Home page
def test_home_page(client):
    response = client.get("/")
    assert response.status_code == 200


# Test 2: Invalid registration data
def test_register_invalid_data(client):
    response = client.post(
        "/register",
        json={
            "name": 1234,
            "email": 12345,
            "password": 12345
        }
    )
    assert response.status_code == 422


# Test 3: Empty question
def test_empty_question(client):
    response = client.post(
        "/ask",
        json={
            "question": "",
            "org_id": "123456789012345678901234"
        }
    )
    assert response.status_code in [401, 400]


# Test 4: Invalid file upload
def test_invalid_file(client):
    response = client.post(
        "/upload?org_id=123456789012345678901234",
        files={
            "file": ("test.exe", b"sample content")
        }
    )
    assert response.status_code in [401, 400]
