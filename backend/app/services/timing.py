from datetime import date, timedelta

from app.models import LatestUsefulAnswer


def latest_useful_answer(
    deadline: date,
    fallback_prep_days: int | None,
    application_days: int | None,
    buffer_days: int,
    today: date,
) -> dict:
    if fallback_prep_days is None or application_days is None:
        return {"status": "uncertain", "date": None, "reason": "missing input"}

    useful_date = deadline - timedelta(
        days=fallback_prep_days + application_days + buffer_days
    )
    if useful_date < today:
        return {"status": "no_useful_window", "date": None}
    return {"status": "ok", "date": useful_date}


def timing_result(
    deadline: date,
    fallback_prep_days: int | None,
    application_days: int | None,
    buffer_days: int,
    today: date,
) -> LatestUsefulAnswer:
    return LatestUsefulAnswer.model_validate(
        latest_useful_answer(
            deadline,
            fallback_prep_days,
            application_days,
            buffer_days,
            today,
        )
    )

