import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest

import database


@pytest.fixture(autouse=True)
def temporary_database(monkeypatch, tmp_path):
    """Keep tests away from the real database file."""
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    database.init_db()
