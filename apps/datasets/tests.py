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
    assert response.data["tenant_id"] == "default"

@pytest.mark.django_db
def test_dataset_summary_not_found(client):
    user = User.objects.create_user(username="tester", password="pass1234")
    client = APIClient()
    client.force_authenticate(user=user)
    response = client.get("/api/v1/datasets/999/summary/")
    assert response.status_code == 404

@pytest.mark.django_db
def test_dataset_summary(tmp_path, settings):
    settings.MEDIA_ROOT = tmp_path
    user = User.objects.create_user(username="tester", password="pass1234")
    client = APIClient()
    client.force_authenticate(user=user)

    # create dataset
    csv = b"value\n1\n2\n3\n"
    file_path = tmp_path / "data.csv"
    file_path.write_bytes(csv)
    dataset = Dataset.objects.create(owner=user, tenant_id="default", name="data.csv", file_path=str(file_path))

    response = client.get(f"/api/v1/datasets/{dataset.id}/summary/")
    assert response.status_code == 200
    assert "value" in response.data

@pytest.mark.django_db
def test_dataset_trend(tmp_path, settings):
    settings.MEDIA_ROOT = tmp_path
    user = User.objects.create_user(username="tester", password="pass1234")
    client = APIClient()
    client.force_authenticate(user=user)

    # create dataset with date column
    csv = b"date,value\n2024-01-01,10\n2024-01-01,20\n2024-01-02,5\n"
    file_path = tmp_path / "trend.csv"
    file_path.write_bytes(csv)
    dataset = Dataset.objects.create(owner=user, tenant_id="default", name="trend.csv", file_path=str(file_path))

    response = client.get(f"/api/v1/datasets/{dataset.id}/trend/")
    assert response.status_code == 200
    assert "trend" in response.data
    assert "2024-01-01" in response.data["trend"]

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
def test_dataset_trend_no_date_column(tmp_path, settings):
    settings.MEDIA_ROOT = tmp_path
    user = User.objects.create_user(username="tester", password="pass1234")
    client = APIClient()
    client.force_authenticate(user=user)

    csv = b"value\n1\n2\n3\n"
    file_path = tmp_path / "nodate.csv"
    file_path.write_bytes(csv)
    dataset = Dataset.objects.create(owner=user, tenant_id="default", name="nodate.csv", file_path=str(file_path))

    response = client.get(f"/api/v1/datasets/{dataset.id}/trend/")
    assert response.status_code == 400
    assert "No date column found" in response.data["error"]
