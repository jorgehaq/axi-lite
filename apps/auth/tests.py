import pytest
from rest_framework.test import APIClient

@pytest.mark.django_db
def test_register_user():
    client = APIClient()
    response = client.post("/api/v1/auth/register/", {"username": "testuser", "password": "pass1234"})
    assert response.status_code == 201
    assert response.data["username"] == "testuser"

@pytest.mark.django_db
def test_login_success():
    client = APIClient()
    client.post("/api/v1/auth/register/", {"username": "testuser", "password": "pass1234"})
    response = client.post("/api/v1/auth/login/", {"username": "testuser", "password": "pass1234"})
    assert response.status_code == 200
    assert "access" in response.data
    assert "refresh" in response.data

@pytest.mark.django_db
def test_login_failure():
    client = APIClient()
    client.post("/api/v1/auth/register/", {"username": "testuser", "password": "pass1234"})
    response = client.post("/api/v1/auth/login/", {"username": "testuser", "password": "wrongpass"})
    assert response.status_code == 401
