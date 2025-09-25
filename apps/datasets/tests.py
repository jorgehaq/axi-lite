import io
import pytest
from rest_framework.test import APIClient
from django.contrib.auth.models import User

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
