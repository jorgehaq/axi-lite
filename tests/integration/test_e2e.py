"""
Integration E2E test - Connects to real Docker services.

Requirements:
- Docker containers running (make docker-dev)
- Database migrations applied
- Services accessible at localhost:8000
"""
import pytest
import os
from rest_framework.test import APIClient
from django.contrib.auth.models import User
from apps.datasets.models import Dataset


@pytest.mark.django_db
@pytest.mark.integration
def test_e2e_dataset_flow(tmp_path, settings):
    """
    End-to-end test for dataset upload and analysis flow.
    
    Steps:
    1. Register user
    2. Login (get JWT token)
    3. Upload CSV dataset
    4. Get dataset summary
    5. Get dataset trend
    """
    settings.MEDIA_ROOT = tmp_path
    client = APIClient()
    
    # Step 1: Register user
    response = client.post("/api/v1/auth/register/", {
        "username": "testuser",
        "password": "testpass123"
    })
    assert response.status_code == 201
    
    # Step 2: Login
    response = client.post("/api/v1/auth/login/", {
        "username": "testuser",
        "password": "testpass123"
    })
    assert response.status_code == 200
    token = response.data["access"]
    
    # Step 3: Upload dataset
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    csv_content = b"date,value\n2024-01-01,10\n2024-01-01,20\n2024-01-02,5\n"
    from django.core.files.uploadedfile import SimpleUploadedFile
    file = SimpleUploadedFile("test.csv", csv_content, content_type="text/csv")
    
    response = client.post("/api/v1/datasets/upload/", {"file": file}, format="multipart")
    assert response.status_code == 201
    dataset_id = response.data["id"]
    
    # Step 4: Get summary
    response = client.get(f"/api/v1/datasets/{dataset_id}/summary/")
    assert response.status_code == 200
    assert "value" in response.data
    
    # Step 5: Get trend
    response = client.get(f"/api/v1/datasets/{dataset_id}/trend/")
    assert response.status_code == 200
    assert "trend" in response.data
    assert "2024-01-01" in response.data["trend"]