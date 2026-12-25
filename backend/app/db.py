import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator


DEFAULT_DB_PATH = Path(__file__).resolve().parents[1] / "sourcewatch.db"
DB_PATH = Path(os.environ.get("DOMINO_DB_PATH", DEFAULT_DB_PATH))

SCHEMA = """
CREATE TABLE IF NOT EXISTS applications (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    organization TEXT NOT NULL,
    deadline DATE NOT NULL,
    timezone TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS requirements (
    id INTEGER PRIMARY KEY,
    description TEXT NOT NULL,
    status TEXT NOT NULL CHECK (
        status IN ('confirmed', 'rejected', 'unknown', 'needs_review', 'unavailable')
    ),
    reviewed_by_user BOOLEAN NOT NULL DEFAULT 0,
    evidence_id INTEGER
);

CREATE TABLE IF NOT EXISTS application_requirements (
    application_id INTEGER NOT NULL REFERENCES applications(id),
    requirement_id INTEGER NOT NULL REFERENCES requirements(id),
    fallback_prep_days INTEGER,
    application_days INTEGER,
    PRIMARY KEY (application_id, requirement_id)
);

CREATE TABLE IF NOT EXISTS change_events (
    id INTEGER PRIMARY KEY, source_id INTEGER NOT NULL, evidence_id INTEGER NOT NULL,
    result_json TEXT NOT NULL, detected_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS source_checks (
    source_id INTEGER PRIMARY KEY,
    checked_at TEXT NOT NULL,
    outcome TEXT NOT NULL,
    message TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS hidden_plans (application_id INTEGER NOT NULL, requirement_id INTEGER NOT NULL, PRIMARY KEY(application_id, requirement_id));

CREATE TABLE IF NOT EXISTS plan_options (
    id INTEGER PRIMARY KEY,
    application_id INTEGER NOT NULL REFERENCES applications(id),
    requirement_id INTEGER NOT NULL REFERENCES requirements(id),
    condition TEXT NOT NULL,
    next_action TEXT NOT NULL,
    status TEXT NOT NULL,
    latest_useful_answer DATE
);
"""


@contextmanager
def connect(db_path: str | Path | None = None) -> Iterator[sqlite3.Connection]:
    path = Path(db_path) if db_path is not None else DB_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def init_db(db_path: str | Path | None = None) -> None:
    with connect(db_path) as connection:
        connection.executescript(SCHEMA)


def set_status(
    requirement_id: int,
    new_status: str,
    reviewed_by_user: bool,
    db_path: str | Path | None = None,
) -> dict:
    allowed_statuses = {
        "confirmed",
        "rejected",
        "unknown",
        "needs_review",
        "unavailable",
    }
    if new_status not in allowed_statuses:
        raise ValueError(f"Invalid requirement status: {new_status}")
    if new_status in {"confirmed", "rejected"} and not reviewed_by_user:
        raise ValueError(
            "confirmed and rejected statuses require reviewed_by_user=true"
        )

    with connect(db_path) as connection:
        cursor = connection.execute(
            """
            UPDATE requirements
            SET status = ?, reviewed_by_user = ?
            WHERE id = ?
            """,
            (new_status, reviewed_by_user, requirement_id),
        )
        if cursor.rowcount == 0:
            raise LookupError(f"Requirement {requirement_id} was not found")
        row = connection.execute(
            "SELECT * FROM requirements WHERE id = ?", (requirement_id,)
        ).fetchone()
        return dict(row)


def get_requirement(requirement_id: int, db_path: str | Path | None = None) -> dict | None:
    with connect(db_path) as connection:
        row = connection.execute(
            "SELECT * FROM requirements WHERE id = ?", (requirement_id,)
        ).fetchone()
        return dict(row) if row is not None else None


def apply_change(
    requirement_id: int,
    evidence_id: int,
    state: str,
    db_path: str | Path | None = None,
) -> dict:
    with connect(db_path) as connection:
        cursor = connection.execute(
            """
            UPDATE requirements
            SET status = ?, reviewed_by_user = 0, evidence_id = ?
            WHERE id = ?
            """,
            (state, evidence_id, requirement_id),
        )
        if cursor.rowcount == 0:
            raise LookupError(f"Requirement {requirement_id} was not found")
        row = connection.execute(
            "SELECT * FROM requirements WHERE id = ?", (requirement_id,)
        ).fetchone()
        return dict(row)

