import hashlib

import pytest

from app.database import connect_database
from app.services.document_processor import extract_document
from app.services.evidence_tracker import (
    EvidenceSentenceNotFoundError,
    SourceNotFoundError,
    save_evidence,
    store_source,
)


def test_saves_exact_sentence_with_paragraph_and_page(make_pdf, tmp_path):
    connection = connect_database(tmp_path / "evidence.db")
    pdf_bytes = make_pdf([["Semester marksheets are accepted. Another rule applies."]])
    source = store_source(
        connection,
        "notice.pdf",
        hashlib.sha256(pdf_bytes).hexdigest(),
        extract_document(pdf_bytes),
    )

    evidence = save_evidence(
        connection, source["id"], "Semester marksheets are accepted."
    )

    assert evidence["sentence"] == "Semester marksheets are accepted."
    assert evidence["paragraph"] == (
        "Semester marksheets are accepted. Another rule applies."
    )
    assert evidence["page"] == 1
    connection.close()


def test_rejects_sentence_not_in_source(make_pdf, tmp_path):
    connection = connect_database(tmp_path / "evidence.db")
    pdf_bytes = make_pdf([["Semester marksheets are accepted."]])
    source = store_source(
        connection,
        "notice.pdf",
        hashlib.sha256(pdf_bytes).hexdigest(),
        extract_document(pdf_bytes),
    )

    with pytest.raises(EvidenceSentenceNotFoundError):
        save_evidence(connection, source["id"], "All applications are accepted.")
    connection.close()


def test_rejects_unknown_source(tmp_path):
    connection = connect_database(tmp_path / "evidence.db")

    with pytest.raises(SourceNotFoundError):
        save_evidence(connection, 1, "Semester marksheets are accepted.")
    connection.close()
