from datetime import date

from app.db import connect, set_status
from app.services.planning_engine import find_affected_applications, generate_plans
from app.services.timing import latest_useful_answer
from app.seed import seed_data


def test_seeded_requirement_finds_both_applications(client):
    applications = find_affected_applications(1, client.app.state.db_path)
    assert [application["name"] for application in applications] == [
        "Internship A",
        "Scholarship B",
    ]
    assert find_affected_applications(999, client.app.state.db_path) == []


def test_status_requires_user_review(client):
    db_path = client.app.state.db_path
    set_status(1, "needs_review", False, db_path)
    try:
        set_status(1, "confirmed", False, db_path)
    except ValueError as error:
        assert "reviewed_by_user=true" in str(error)
    else:
        raise AssertionError("Unreviewed confirmation must be rejected")

    updated = set_status(1, "confirmed", True, db_path)
    assert updated["status"] == "confirmed"
    assert updated["reviewed_by_user"] == 1


def test_review_endpoint_requires_user_review_and_allows_reviewed_status(client):
    response = client.patch(
        "/requirements/1",
        json={"status": "confirmed", "reviewed_by_user": False},
    )
    assert response.status_code == 400

    response = client.patch(
        "/requirements/1",
        json={"status": "rejected", "reviewed_by_user": True},
    )
    assert response.status_code == 200
    assert response.json()["status"] == "rejected"
    plans = client.get("/applications/1/plans?today=2026-07-01").json()
    assert next(plan for plan in plans[0]["options"] if plan["condition"] == "rejected")["active"]


def test_timing_dates_buffers_missing_inputs_and_past_deadline():
    today = date(2026, 7, 1)
    internship = date(2026, 7, 20)
    scholarship = date(2026, 7, 25)
    assert latest_useful_answer(internship, 5, 1, 0, today) == {
        "status": "ok",
        "date": date(2026, 7, 14),
    }
    assert latest_useful_answer(scholarship, 5, 1, 0, today) == {
        "status": "ok",
        "date": date(2026, 7, 19),
    }
    assert latest_useful_answer(internship, 5, 1, 1, today)["date"] == date(
        2026, 7, 13
    )
    assert latest_useful_answer(internship, None, 1, 0, today) == {
        "status": "uncertain",
        "date": None,
        "reason": "missing input",
    }
    assert latest_useful_answer(internship, 5, 1, 0, date(2026, 7, 15)) == {
        "status": "no_useful_window",
        "date": None,
    }


def test_generation_returns_three_plans_and_blocks_late_rejection(client):
    application = {
        "deadline": "2026-07-20",
        "fallback_prep_days": 5,
        "application_days": 1,
    }
    requirement = {
        "status": "needs_review",
        "fallback_prep_days": 5,
        "application_days": 1,
    }
    plans = generate_plans(application, requirement, date(2026, 7, 1))
    assert len(plans) == 3
    assert [plan.condition for plan in plans] == ["accepted", "rejected", "unknown"]
    assert plans[2].active is True
    assert "acceptance" not in plans[2].next_action.lower()
    assert "rejected" not in plans[2].next_action.lower()

    late_plans = generate_plans(application, requirement, date(2026, 7, 18))
    rejected = next(plan for plan in late_plans if plan.condition == "rejected")
    assert rejected.status == "blocked"


def test_unknown_requirement_and_question_are_clearly_unverified(client):
    client.patch("/requirements/1", json={"status": "unknown", "reviewed_by_user": True})
    plan = client.get("/applications/1/plans?today=2026-07-01").json()[0]
    assert plan["status"] == "unknown"
    assert next(option for option in plan["options"] if option["condition"] == "unknown")["active"]
    assert "Internship A Team" in plan["question_draft"]
    assert "?" in plan["question_draft"]


def test_seed_is_idempotent(client):
    db_path = client.app.state.db_path
    seed_data(db_path)
    seed_data(db_path)
    with connect(db_path) as connection:
        assert connection.execute("SELECT COUNT(*) FROM applications").fetchone()[0] == 2
        assert connection.execute("SELECT COUNT(*) FROM requirements").fetchone()[0] == 1
        assert (
            connection.execute("SELECT COUNT(*) FROM application_requirements").fetchone()[0]
            == 2
        )


def test_plan_endpoint_date_parameter_and_health(client):
    assert client.get("/health").json() == {"status": "ok"}
    response = client.get("/applications/1/plans?today=2026-07-01")
    assert response.status_code == 200
    plan = response.json()[0]
    assert len(plan["options"]) == 3
    assert plan["options"][0]["active"] is True
    assert plan["timing"]["date"] == "2026-07-14"
    assert client.get("/applications/999/plans").status_code == 404


def test_create_and_list_applications(client):
    created = client.post(
        "/applications",
        json={
            "name": "Application C",
            "organization": "Application C Office",
            "deadline": "2026-08-01",
            "timezone": "UTC",
        },
    )
    assert created.status_code == 201
    assert created.json()["name"] == "Application C"
    listed = client.get("/applications")
    assert listed.status_code == 200
    assert [application["name"] for application in listed.json()] == [
        "Internship A",
        "Scholarship B",
        "Application C",
    ]
