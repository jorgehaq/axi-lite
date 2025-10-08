import io
import pytest
import pandas as pd
from rest_framework.test import APIClient
from django.contrib.auth.models import User

from .models import Dataset


@pytest.mark.django_db
def test_upload_csv(tmp_path, settings):
    settings.MEDIA_ROOT = tmp_path
    user = User.objects.create_user(username="tester", password="pass1234")
    client = APIClient()
    client.force_authenticate(user=user)

    csv_content = b"col1,col2\n1,2\n3,4\n"
    file = io.BytesIO(csv_content)
    file.name = "test.csv"

    response = client.post("/api/v1/datasets/upload/", {"file": file}, format="multipart")
    assert response.status_code == 201
    assert response.data["name"] == "test.csv"
    assert "row_count" in response.data
    assert response.data["row_count"] == 2


@pytest.mark.django_db
def test_upload_invalid_file(tmp_path, settings):
    settings.MEDIA_ROOT = tmp_path
    user = User.objects.create_user(username="tester", password="pass1234")
    client = APIClient()
    client.force_authenticate(user=user)

    file = io.BytesIO(b"not,a,csv")
    file.name = "data.txt"

    response = client.post("/api/v1/datasets/upload/", {"file": file}, format="multipart")
    assert response.status_code == 400
    assert "Only CSV files allowed" in response.data["error"]


@pytest.mark.django_db
def test_upload_v2(tmp_path, settings):
    """Test upload con nuevo modelo v2"""
    settings.MEDIA_ROOT = tmp_path
    user = User.objects.create_user(username="test", password="test")
    client = APIClient()
    client.force_authenticate(user=user)
    
    csv_content = b"ciudad,monto\nBogota,1000\nMedellin,2000\n"
    file = io.BytesIO(csv_content)
    file.name = "test.csv"
    
    response = client.post(
        "/api/v1/datasets/upload/",
        {"file": file},
        format="multipart"
    )
    
    assert response.status_code == 201
    assert "id" in response.data
    assert response.data["row_count"] == 2
    assert "ciudad" in response.data["columns"]
    
    dataset = Dataset.objects.get(id=response.data["id"])
    assert dataset.columns_schema == {"ciudad": "object", "monto": "int64"}
    assert dataset.row_count == 2


@pytest.mark.django_db
def test_schema_endpoint(tmp_path, settings):
    """Test endpoint schema para AIDE"""
    settings.MEDIA_ROOT = tmp_path
    user = User.objects.create_user(username="test", password="test")
    client = APIClient()
    client.force_authenticate(user=user)
    
    csv_content = b"ciudad,monto\nBogota,1000\nMedellin,2000\n"
    file = io.BytesIO(csv_content)
    file.name = "test.csv"
    
    response = client.post("/api/v1/datasets/upload/", {"file": file}, format="multipart")
    dataset_id = response.data["id"]
    
    response = client.get(f"/api/v1/datasets/{dataset_id}/schema/")
    
    assert response.status_code == 200
    assert response.data["dataset_id"] == dataset_id
    assert len(response.data["columns"]) == 2
    assert response.data["columns"][0]["name"] in ["ciudad", "monto"]


@pytest.mark.django_db
def test_download_endpoint(tmp_path, settings):
    """Test endpoint download para AIDE"""
    settings.MEDIA_ROOT = tmp_path
    user = User.objects.create_user(username="test", password="test")
    client = APIClient()
    client.force_authenticate(user=user)
    
    csv_content = b"ciudad,monto\nBogota,1000\nMedellin,2000\n"
    file = io.BytesIO(csv_content)
    file.name = "test.csv"
    
    response = client.post("/api/v1/datasets/upload/", {"file": file}, format="multipart")
    dataset_id = response.data["id"]
    
    response = client.get(f"/api/v1/datasets/{dataset_id}/download/")
    
    assert response.status_code == 200
    assert 'text/csv' in response['Content-Type']


@pytest.mark.django_db
def test_list_datasets(tmp_path, settings):
    """Test listar datasets por tenant"""
    settings.MEDIA_ROOT = tmp_path
    user = User.objects.create_user(username="test", password="test")
    client = APIClient()
    client.force_authenticate(user=user)
    
    csv_content = b"ciudad,monto\nBogota,1000\n"
    file = io.BytesIO(csv_content)
    file.name = "test.csv"
    
    client.post("/api/v1/datasets/upload/", {"file": file}, format="multipart", HTTP_X_TENANT_ID="acme")
    
    file.seek(0)
    client.post("/api/v1/datasets/upload/", {"file": file}, format="multipart", HTTP_X_TENANT_ID="acme")
    
    response = client.get("/api/v1/datasets/", HTTP_X_TENANT_ID="acme")
    
    assert response.status_code == 200
    assert "datasets" in response.data
    assert len(response.data["datasets"]) == 2