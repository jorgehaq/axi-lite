# tests/integration/test_e2e.py
import pytest
from rest_framework.test import APIClient
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile


@pytest.mark.django_db
@pytest.mark.integration
def test_complete_workflow(tmp_path, settings):
    """
    E2E: Register → Login → Upload → Schema → Summary → Download
    """
    settings.MEDIA_ROOT = tmp_path
    client = APIClient()
    
    # 1. Register
    response = client.post("/api/v1/auth/register/", {
        "username": "e2euser",
        "password": "secure123"
    })
    assert response.status_code == 201
    
    # 2. Login
    response = client.post("/api/v1/auth/login/", {
        "username": "e2euser",
        "password": "secure123"
    })
    assert response.status_code == 200
    token = response.data["access"]
    
    # 3. Upload CSV
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    csv_content = b"ciudad,monto,cantidad\nBogota,1000,5\nMedellin,2000,10\nCali,1500,8\n"
    file = SimpleUploadedFile("ventas.csv", csv_content, content_type="text/csv")
    
    response = client.post(
        "/api/v1/datasets/upload/",
        {"file": file},
        format="multipart",
        HTTP_X_TENANT_ID="company_x"
    )
    assert response.status_code == 201
    dataset_id = response.data["id"]
    assert response.data["row_count"] == 3
    assert response.data["columns"] == ["ciudad", "monto", "cantidad"]
    
    # 4. Get Schema (AIDE integration)
    response = client.get(f"/api/v1/datasets/{dataset_id}/schema/")
    assert response.status_code == 200
    assert response.data["dataset_id"] == dataset_id
    assert len(response.data["columns"]) == 3
    
    # 5. Get Summary (pre-calculated)
    response = client.get(f"/api/v1/datasets/{dataset_id}/summary/")
    assert response.status_code == 200
    assert "monto" in response.data
    assert "mean" in response.data["monto"]
    
    # 6. Download CSV
    response = client.get(f"/api/v1/datasets/{dataset_id}/download/")
    assert response.status_code == 200
    assert b"ciudad,monto,cantidad" in response.content
    
    # 7. List datasets
    response = client.get("/api/v1/datasets/", HTTP_X_TENANT_ID="company_x")
    assert response.status_code == 200
    assert len(response.data["datasets"]) == 1


@pytest.mark.django_db
@pytest.mark.integration
def test_multi_tenant_isolation(tmp_path, settings):
    """
    Verificar aislamiento entre tenants
    """
    settings.MEDIA_ROOT = tmp_path
    client = APIClient()
    
    user = User.objects.create_user(username="user", password="pass")
    client.force_authenticate(user=user)
    
    csv = SimpleUploadedFile("data.csv", b"col1\n1\n2\n", content_type="text/csv")
    
    # Upload para tenant A
    csv.seek(0)
    resp_a = client.post(
        "/api/v1/datasets/upload/",
        {"file": csv},
        format="multipart",
        HTTP_X_TENANT_ID="tenant_a"
    )
    
    # Upload para tenant B
    csv.seek(0)
    resp_b = client.post(
        "/api/v1/datasets/upload/",
        {"file": csv},
        format="multipart",
        HTTP_X_TENANT_ID="tenant_b"
    )
    
    # List tenant A (debe ver solo su dataset)
    response = client.get("/api/v1/datasets/", HTTP_X_TENANT_ID="tenant_a")
    assert len(response.data["datasets"]) == 1
    assert response.data["datasets"][0]["id"] == resp_a.data["id"]
    
    # List tenant B (debe ver solo su dataset)
    response = client.get("/api/v1/datasets/", HTTP_X_TENANT_ID="tenant_b")
    assert len(response.data["datasets"]) == 1
    assert response.data["datasets"][0]["id"] == resp_b.data["id"]


@pytest.mark.django_db
@pytest.mark.integration
def test_performance_large_file(tmp_path, settings):
    """
    Test upload de archivo ~10MB con validación de timeout
    """
    settings.MEDIA_ROOT = tmp_path
    user = User.objects.create_user(username="perf", password="pass")
    client = APIClient()
    client.force_authenticate(user=user)
    
    # Generar CSV de ~10MB
    rows = [b"value,quantity\n"]
    for i in range(500000):  # ~10MB
        rows.append(f"{i},{i*2}\n".encode())
    content = b"".join(rows)
    
    file = SimpleUploadedFile("large.csv", content, content_type="text/csv")
    
    import time
    start = time.time()
    
    response = client.post(
        "/api/v1/datasets/upload/",
        {"file": file},
        format="multipart"
    )
    
    elapsed = time.time() - start
    
    assert response.status_code == 201
    assert response.data["row_count"] == 500000
    assert elapsed < 30  # Upload + stats < 30 segundos
    