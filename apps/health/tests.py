import pytest
from rest_framework.test import APIClient

@pytest.mark.django_db
def test_healthcheck_ok(tmp_path, settings):
    settings.MEDIA_ROOT = tmp_path  # simulate media storage present
    client = APIClient()
    response = client.get("/api/v1/health/")
    assert response.status_code == 200
    assert response.data["status"] == "ok"
    assert response.data["database"] == "ok"
    assert response.data["storage"] == "ok"
