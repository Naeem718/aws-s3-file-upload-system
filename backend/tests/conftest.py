"""Shared pytest fixtures for backend tests."""
import sys
from pathlib import Path
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

# Make `backend/` importable when running pytest from anywhere.
BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

import main  # noqa: E402


@pytest.fixture
def client():
    """A FastAPI TestClient bound to the real `app` from main.py."""
    return TestClient(main.app)


@pytest.fixture
def mock_s3_put(monkeypatch):
    """Patch s3_client.put_object with a MagicMock; yield the mock for assertions."""
    mock = MagicMock(return_value={"ResponseMetadata": {"HTTPStatusCode": 200}})
    monkeypatch.setattr(main.s3_client, "put_object", mock)
    return mock


@pytest.fixture
def set_bucket(monkeypatch):
    """Return a callable that sets main.S3_BUCKET_NAME to the given value."""
    def _set(name):
        monkeypatch.setattr(main, "S3_BUCKET_NAME", name)
    return _set
