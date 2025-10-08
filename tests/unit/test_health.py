import pytest
from rest_framework.test import APIClient
from django.conf import settings
import os


@pytest.mark.django_db
def test_health_endpoint(tmp_path):
    """Test health endpoint returns ok."""
    # Ensure MEDIA_ROOT exists for the test
    media_dir = settings.MEDIA_ROOT
    os.makedirs(media_dir, exist_ok=True)

    client = APIClient()
    response = client.get("/api/v1/health/")

    assert response.status_code == 200
    assert response.data["status"] == "ok"
    assert response.data["database"] == "ok"
    assert response.data["storage"] == "ok"