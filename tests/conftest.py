import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.repository import SymptomRepository


@pytest.fixture
def repo(tmp_path):
    return SymptomRepository(str(tmp_path / "test.db"))


@pytest.fixture
def client(tmp_path):
    return TestClient(create_app(str(tmp_path / "api.db")))
