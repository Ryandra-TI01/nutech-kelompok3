from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    """Provide an isolated TestClient backed by an in-memory SQLite database."""
    test_settings = Settings(
        app_name="NuTech Digital E-Commerce API (Test)",
        app_env="testing",
        app_version="1.0.0",
        database_url="sqlite:///:memory:",
        log_level="INFO",
    )
    app = create_app(settings=test_settings, use_static_pool=True)
    with TestClient(app) as test_client:
        yield test_client
