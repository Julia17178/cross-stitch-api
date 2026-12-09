"""Shared pytest fixtures for Cross-Stitch Catalog API tests."""

from collections.abc import Generator
import pytest
from starlette.testclient import TestClient

from app.auth.users import Role, get_demo_token_for_role
from app.core.config import Settings
from app.main import app, init_app_state

@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    """Provide a TestClient with isolated, fresh in-memory services per test."""
    init_app_state(app)
    with TestClient(app) as test_client:
        yield test_client

@pytest.fixture
def demo_settings() -> Settings:
    """Load default demonstration token settings."""
    return Settings()

@pytest.fixture
def member_headers(demo_settings: Settings) -> dict[str, str]:
    """Provide Authorization headers for a valid member token."""
    token = get_demo_token_for_role(Role.MEMBER, demo_settings)
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture
def admin_headers(demo_settings: Settings) -> dict[str, str]:
    """Provide Authorization headers for a valid administrator token."""
    token = get_demo_token_for_role(Role.ADMIN, demo_settings)
    return {"Authorization": f"Bearer {token}"}
