from datetime import date, timedelta
from pathlib import Path

from app.db import connect
from app.models import PlanOption
from app.services.timing import timing_result


def find_affected_applications(
    requirement_id: int, db_path: str | Path | None = None
) -> list[dict]:
    with connect(db_path) as connection:
        rows = connection.execute(
            """
            SELECT a.id, a.name, a.organization, a.deadline, a.timezone,
                   ar.fallback_prep_days, ar.application_days
            FROM applications AS a
            JOIN application_requirements AS ar ON ar.application_id = a.id
            WHERE ar.requirement_id = ?
            ORDER BY a.id
            """,
            (requirement_id,),
        ).fetchall()
        return [dict(row) for row in rows]


def generate_plans(
    application: dict,
    requirement: dict,
    today: date,
    buffer_days: int = 0,
) -> list[PlanOption]:
    deadline_value = application["deadline"]
    deadline = (
        deadline_value
        if isinstance(deadline_value, date)
        else date.fromisoformat(deadline_value)
    )
    prep_days = requirement.get("fallback_prep_days")
    application_days = requirement.get("application_days")
    current_status = requirement["status"]

    active_condition = (
        "accepted"
        if current_status == "confirmed"
        else "rejected"
        if current_status == "rejected"
        else "unknown"
    )
    answer_timing = timing_result(
        deadline,
        prep_days,
        application_days,
        buffer_days,
        today,
    )

    if prep_days is None:
        rejected_action = "Prepare the consolidated marksheet (preparation time unknown)"
        rejected_status = "possible"
    else:
        rejected_action = f"Prepare the consolidated marksheet ({prep_days} days)"
        completion_date = today
        if application_days is not None:
            completion_date += timedelta(days=prep_days + application_days)
        rejected_status = (
            "blocked"
            if application_days is not None and completion_date > deadline
            else "possible"
        )

    return [
        PlanOption(
            condition="accepted",
            next_action="Continue preparing individual semester marksheets",
            status="possible",
            active=active_condition == "accepted",
        ),
        PlanOption(
            condition="rejected",
            next_action=rejected_action,
            status=rejected_status,
            active=active_condition == "rejected",
        ),
        PlanOption(
            condition="unknown",
            next_action=(
                "Ask the organization for clarification; optionally start the "
                "consolidated marksheet as a hedge"
            ),
            status="uncertain",
            active=active_condition == "unknown",
            latest_useful_answer=answer_timing,
        ),
    ]

