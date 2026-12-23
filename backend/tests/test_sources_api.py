import sqlite3
from datetime import datetime

from fastapi.testclient import TestClient

from app.main import create_app


def _upload_source(client, pdf_bytes):
    response = client.post(
        "/sources",
        files={"file": ("notice.pdf", pdf_bytes, "application/pdf")},
    )
    assert response.status_code == 201
    return response.json()


def test_source_upload_extracts_and_stores_document(make_pdf, tmp_path):
    client = TestClient(create_app(tmp_path / "api.db"))
    uploaded = _upload_source(
        client, make_pdf([["Semester marksheets are accepted."]])
    )

    assert uploaded["version"] == 1
    assert len(uploaded["content_hash"]) == 64
    assert uploaded["pages"] == [
        {"page": 1, "paragraphs": ["Semester marksheets are accepted."]}
    ]


def test_evidence_endpoint_saves_sentence_or_returns_error(make_pdf, tmp_path):
    client = TestClient(create_app(tmp_path / "api.db"))
    source = _upload_source(client, make_pdf([["Semester marksheets are accepted."]]))

    saved = client.post(
        f"/sources/{source['id']}/evidence",
        json={"sentence": "Semester marksheets are accepted."},
    )
    missing = client.post(
        f"/sources/{source['id']}/evidence",
        json={"sentence": "All applications are accepted."},
    )

    assert saved.status_code == 201
    assert saved.json()["page"] == 1
    assert missing.status_code == 422


def test_compare_returns_evidence_result_and_advances_version(
    make_pdf, tmp_path
):
    client = TestClient(create_app(tmp_path / "api.db"))
    source = _upload_source(
        client,
        make_pdf([["Semester marksheets are accepted."]]),
    )
    client.post(
        f"/sources/{source['id']}/evidence",
        json={"sentence": "Semester marksheets are accepted."},
    )

    response = client.post(
        f"/sources/{source['id']}/compare",
        files={
            "file": (
                "updated.pdf",
                make_pdf([["Semester marksheets are not accepted."]]),
                "application/pdf",
            )
        },
    )
    connection = sqlite3.connect(tmp_path / "api.db")
    version = connection.execute(
        "SELECT version FROM sources WHERE id = ?", (source["id"],)
    ).fetchone()[0]
    connection.close()

    assert response.status_code == 200
    result = response.json()[0]
    assert set(result) == {
        "evidence_id",
        "change_type",
        "status",
        "old_text",
        "new_text",
        "old_context",
        "new_context",
        "page",
        "message",
        "detected_at",
    }
    assert result["change_type"] == "sentence_changed"
    assert result["status"] == "needs_review"
    datetime.fromisoformat(result["detected_at"])
    assert version == 2


def test_unreadable_updated_pdf_marks_evidence_unavailable(make_pdf, tmp_path):
    client = TestClient(create_app(tmp_path / "api.db"))
    source = _upload_source(client, make_pdf([["Semester marksheets are accepted."]]))
    client.post(
        f"/sources/{source['id']}/evidence",
        json={"sentence": "Semester marksheets are accepted."},
    )

    response = client.post(
        f"/sources/{source['id']}/compare",
        files={"file": ("broken.pdf", b"not a PDF", "application/pdf")},
    )

    assert response.status_code == 200
    assert response.json()[0]["change_type"] == "unreadable"
    assert response.json()[0]["status"] == "unavailable"
    connection = sqlite3.connect(tmp_path / "api.db")
    version = connection.execute(
        "SELECT version FROM sources WHERE id = ?", (source["id"],)
    ).fetchone()[0]
    connection.close()
    assert version == 1


def test_compare_unknown_source_returns_404(tmp_path):
    client = TestClient(create_app(tmp_path / "api.db"))

    response = client.post(
        "/sources/99/compare",
        files={"file": ("notice.pdf", b"invalid", "application/pdf")},
    )

    assert response.status_code == 404
