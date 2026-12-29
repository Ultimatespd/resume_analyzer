import json
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from models import Analysis, AnalysisListItem, SavedAnalysis

DB_PATH = Path(__file__).resolve().parents[1] / "resume_analyzer.db"
PREVIEW_CHARS = 100

SCHEMA = """
CREATE TABLE IF NOT EXISTS analyses (
    id INTEGER PRIMARY KEY,
    created_at TEXT NOT NULL,
    resume_filename TEXT NOT NULL,
    resume_text TEXT NOT NULL,
    job_description TEXT NOT NULL,
    score INTEGER NOT NULL,
    summary TEXT NOT NULL,
    recommendations TEXT NOT NULL
)
"""


@contextmanager
def _connect() -> Iterator[sqlite3.Connection]:
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    try:
        # Commits on success and rolls back on error, but does not close.
        with connection:
            yield connection
    finally:
        connection.close()


def init_db() -> None:
    with _connect() as connection:
        connection.execute(SCHEMA)


def save_analysis(
    resume_filename: str,
    resume_text: str,
    job_description: str,
    analysis: Analysis,
) -> None:
    result = analysis.model_dump()
    with _connect() as connection:
        connection.execute(
            "INSERT INTO analyses (created_at, resume_filename, resume_text,"
            " job_description, score, summary, recommendations)"
            " VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                datetime.now(timezone.utc).isoformat(),
                resume_filename,
                resume_text,
                job_description,
                result["score"],
                result["summary"],
                json.dumps(result["recommendations"]),
            ),
        )


def list_analyses() -> list[AnalysisListItem]:
    """Return every saved analysis, newest first."""
    with _connect() as connection:
        rows = connection.execute(
            "SELECT id, created_at, resume_filename, score,"
            " substr(job_description, 1, ?) AS job_description_preview"
            " FROM analyses ORDER BY id DESC",
            (PREVIEW_CHARS,),
        ).fetchall()
    return [AnalysisListItem(**row) for row in rows]


def get_analysis(analysis_id: int) -> SavedAnalysis | None:
    with _connect() as connection:
        row = connection.execute(
            "SELECT id, created_at, resume_filename, job_description, score,"
            " summary, recommendations FROM analyses WHERE id = ?",
            (analysis_id,),
        ).fetchone()
    if row is None:
        return None
    return SavedAnalysis(
        **{**row, "recommendations": json.loads(row["recommendations"])}
    )
