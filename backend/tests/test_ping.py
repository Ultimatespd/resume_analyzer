from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from main import app
from services import gemini_client

client = TestClient(app)


@pytest.fixture(autouse=True)
def gemini_env(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.delenv("GEMINI_MODEL", raising=False)


def stub_model(monkeypatch, generate):
    sdk = MagicMock()
    sdk.__enter__.return_value.models.generate_content = generate
    monkeypatch.setattr(gemini_client.genai, "Client", lambda **kwargs: sdk)


def test_returns_gemini_message(monkeypatch):
    stub_model(monkeypatch, lambda *a, **k: SimpleNamespace(text="Online!\n"))
    response = client.get("/api/ping-gemini")
    assert response.status_code == 200
    assert response.json() == {
        "model": gemini_client.DEFAULT_MODEL,
        "message": "Online!",
    }


def test_missing_key_returns_502(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY")
    response = client.get("/api/ping-gemini")
    assert response.status_code == 502
    assert "GEMINI_API_KEY" in response.json()["detail"]


def test_sdk_failure_returns_502_without_leaking_details(monkeypatch):
    def fail(*args, **kwargs):
        raise RuntimeError("secret upstream detail")

    stub_model(monkeypatch, fail)
    response = client.get("/api/ping-gemini")
    assert response.status_code == 502
    assert "secret" not in response.json()["detail"]
