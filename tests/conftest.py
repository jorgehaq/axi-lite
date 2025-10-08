"""
Pytest configuration and fixtures.
Mocks for unit tests.
"""
import pytest
from unittest.mock import MagicMock, patch
from django.core.files.uploadedfile import SimpleUploadedFile


@pytest.fixture
def mock_file():
    """Mock CSV file for upload tests."""
    content = b"col1,col2\n1,2\n3,4\n"
    return SimpleUploadedFile("test.csv", content, content_type="text/csv")


@pytest.fixture
def mock_dataset_file(tmp_path):
    """Create a real CSV file in tmp directory."""
    csv_content = b"value\n1\n2\n3\n"
    file_path = tmp_path / "data.csv"
    file_path.write_bytes(csv_content)
    return file_path