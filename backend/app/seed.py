import argparse
from pathlib import Path

from app.db import connect, init_db


def seed_data(db_path: str | Path | None = None) -> None:
    init_db(db_path)
    with connect(db_path) as connection:
        connection.executemany(
            """
            INSERT OR IGNORE INTO applications (id, name, organization, deadline, timezone)
            VALUES (?, ?, ?, ?, ?)
            """,
            [
                (1, "Internship A", "Internship A Team", "2026-07-20", "UTC"),
                (2, "Scholarship B", "Scholarship B Office", "2026-07-25", "UTC"),
            ],
        )
        connection.execute(
            """
            INSERT OR IGNORE INTO requirements
                (id, description, status, reviewed_by_user, evidence_id)
            VALUES (1, ?, 'confirmed', 1, 1)
            """,
            ("Individual semester marksheets are accepted",),
        )
        connection.executemany(
            """
            INSERT OR IGNORE INTO application_requirements
                (application_id, requirement_id, fallback_prep_days, application_days)
            VALUES (?, 1, 5, 1)
            """,
            [(1,), (2,)],
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="Initialize and seed SourceWatch.")
    parser.add_argument("--db", type=Path, default=None, help="SQLite database path")
    args = parser.parse_args()
    seed_data(args.db)


if __name__ == "__main__":
    main()

