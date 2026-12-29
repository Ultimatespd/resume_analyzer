import sqlite3
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

import database
from main import app
from models import Analysis
from services import gemini_client

client = TestClient(app)

ANALYSIS = Analysis(
    score=72,
    summary="Good match.",
    recommendations=[{"category": "skill_gap", "text": "Show Docker work."}],
)


def analyze(monkeypatch, filename="cv.md", job="Python developer"):
    monkeypatch.setattr(gemini_client, "analyze", lambda *args: ANALYSIS)
    return client.post(
        "/api/analyze",
        files={"resume": (filename, b"# Ada")},
        data={"job_description": job},
    )


@pytest.fixture
def broken_database(monkeypatch, tmp_path):
    # A directory cannot be opened as a database file.
    monkeypatch.setattr(database, "DB_PATH", tmp_path)


def test_startup_creates_database_and_keeps_existing_data(monkeypatch, tmp_path):
    path = tmp_path / "new.db"
    monkeypatch.setattr(database, "DB_PATH", path)
    with TestClient(app):
        assert path.exists()
        database.save_analysis("cv.md", "# Ada", "job", ANALYSIS)
    with TestClient(app) as restarted:
        assert len(restarted.get("/api/analyses").json()) == 1


def test_analysis_is_saved_with_its_inputs(monkeypatch):
    assert analyze(monkeypatch).json()["saved"] is True

    connection = sqlite3.connect(database.DB_PATH)
    row = connection.execute(
        "SELECT resume_text, job_description FROM analyses"
    ).fetchone()
    connection.close()
    assert row == ("# Ada", "Python developer")


def test_lists_newest_first_with_preview(monkeypatch):
    analyze(monkeypatch, "old.md")
    analyze(monkeypatch, "new.md", job="x" * 500)

    items = client.get("/api/analyses").json()
    assert [item["resume_filename"] for item in items] == ["new.md", "old.md"]
    assert items[0]["score"] == 72
    assert items[0]["job_description_preview"] == "x" * database.PREVIEW_CHARS
    created_at = datetime.fromisoformat(items[0]["created_at"])
    assert created_at.utcoffset() == timedelta(0)
    assert datetime.now(timezone.utc) - created_at < timedelta(minutes=1)


def test_returns_full_saved_analysis(monkeypatch):
    analyze(monkeypatch)
    analysis_id = client.get("/api/analyses").json()[0]["id"]

    body = client.get(f"/api/analyses/{analysis_id}").json()
    assert body.pop("created_at")
    assert body == {
        **ANALYSIS.model_dump(),
        "id": analysis_id,
        "resume_filename": "cv.md",
        "job_description": "Python developer",
    }


def test_unknown_analysis_returns_404():
    response = client.get("/api/analyses/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Analysis not found."


def test_failed_save_still_returns_analysis(monkeypatch, broken_database):
    response = analyze(monkeypatch)
    assert response.status_code == 200
    assert response.json() == {**ANALYSIS.model_dump(), "saved": False}


def test_database_failure_returns_readable_500(broken_database):
    response = client.get(
        "/api/analyses", headers={"Origin": "http://localhost:5173"}
    )
    assert response.status_code == 500
    assert "Could not read saved analyses" in response.json()["detail"]
    assert "access-control-allow-origin" in response.headers
