import pytest
import io
from unittest.mock import MagicMock, patch
from django.core.files.uploadedfile import SimpleUploadedFile


@pytest.fixture
def mock_csv_file():
    """Mock CSV file for upload tests."""
    content = b"ciudad,monto\nBogota,1000\nMedellin,2000\nCali,1500\n"
    return SimpleUploadedFile("test.csv", content, content_type="text/csv")


@pytest.fixture
def mock_numeric_csv():
    """CSV with numeric columns for stats testing."""
    content = b"value,quantity\n10,5\n20,10\n30,15\n"
    return SimpleUploadedFile("numeric.csv", content, content_type="text/csv")


@pytest.fixture
def mock_large_csv():
    """Large CSV for size validation."""
    rows = [b"col1,col2,col3\n"]
    for i in range(10000):
        rows.append(f"{i},value{i},data{i}\n".encode())
    content = b"".join(rows)
    return SimpleUploadedFile("large.csv", content, content_type="text/csv")


@pytest.fixture
def authenticated_client(client, django_user_model):
    """Client with authenticated user."""
    user = django_user_model.objects.create_user(
        username="testuser",
        password="testpass123"
    )
    client.force_authenticate(user=user)
    return client, user