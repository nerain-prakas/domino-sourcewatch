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
    assert next(plan for plan in plans if plan["condition"] == "rejected")["active"]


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


def test_unknown_requirement_text_is_clearly_unverified(client):
    response = client.post(
        "/changes",
        json={
            "change_id": 1,
            "evidence_id": 1,
            "requirement_id": 1,
            "state": "needs_review",
            "old_text": "Individual semester marksheets are accepted.",
            "new_text": None,
        },
    )
    assert response.status_code == 200
    requirement = response.json()["requirement"]
    assert requirement["status"] == "needs_review"
    assert requirement["description"].startswith("Unverified requirement:")


def test_question_is_a_draft_and_contains_organization(client):
    response = client.get("/applications/1/question")
    assert response.status_code == 200
    question = response.json()
    assert "Internship A Team" in question["draft"]
    assert "?" in question["draft"]
    assert question["sent"] is False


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


def test_change_validation_and_missing_requirement(client):
    invalid_state = client.post(
        "/changes",
        json={
            "change_id": 1,
            "evidence_id": 1,
            "requirement_id": 1,
            "state": "confirmed",
            "old_text": "old",
            "new_text": "new",
        },
    )
    assert invalid_state.status_code == 422

    missing_requirement = client.post(
        "/changes",
        json={
            "change_id": 2,
            "evidence_id": 99,
            "requirement_id": 999,
            "state": "unavailable",
            "old_text": "old",
            "new_text": None,
        },
    )
    assert missing_requirement.status_code == 404
    assert "Requirement 999 was not found" in missing_requirement.json()["detail"]


def test_change_response_includes_affected_apps_and_three_plans(client):
    response = client.post(
        "/changes",
        json={
            "change_id": 1,
            "evidence_id": 1,
            "requirement_id": 1,
            "state": "needs_review",
            "old_text": "Individual semester marksheets are accepted.",
            "new_text": None,
        },
    )
    assert response.status_code == 200
    result = response.json()
    assert [app["name"] for app in result["affected_applications"]] == [
        "Internship A",
        "Scholarship B",
    ]
    assert all(len(app["plans"]) == 3 for app in result["affected_applications"])
    assert result["affected_applications"][0]["latest_useful_answer"]["date"] == "2026-07-14"
    assert result["affected_applications"][1]["latest_useful_answer"]["date"] == "2026-07-19"


def test_plan_endpoint_date_parameter_and_health(client):
    assert client.get("/health").json() == {"status": "ok"}
    response = client.get("/applications/1/plans?today=2026-07-01")
    assert response.status_code == 200
    assert len(response.json()) == 3
    assert response.json()[0]["active"] is True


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


def test_cors_allows_both_local_frontend_origins(client):
    for origin in ("http://localhost:3000", "http://localhost:5173"):
        response = client.options(
            "/applications",
            headers={
                "Origin": origin,
                "Access-Control-Request-Method": "GET",
            },
        )
        assert response.headers["access-control-allow-origin"] == origin

