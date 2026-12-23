import hashlib

from app.database import connect_database
from app.services.change_comparator import (
    compare_evidence,
    detected_timestamp,
    get_source_evidence,
    unreadable_result,
    update_source_version,
)
from app.services.document_processor import extract_document
from app.services.evidence_tracker import save_evidence, store_source


def _save_evidence(make_pdf, tmp_path, original_paragraph, sentence):
    connection = connect_database(tmp_path / "comparison.db")
    pdf_bytes = make_pdf([[original_paragraph]])
    source = store_source(
        connection,
        "notice.pdf",
        hashlib.sha256(pdf_bytes).hexdigest(),
        extract_document(pdf_bytes),
    )
    evidence = save_evidence(connection, source["id"], sentence)
    return connection, source, evidence


def _compare(make_pdf, tmp_path, original, sentence, updated_pages):
    connection, source, evidence = _save_evidence(
        make_pdf, tmp_path, original, sentence
    )
    result = compare_evidence(
        evidence,
        extract_document(make_pdf(updated_pages)),
        "2026-12-23T00:00:00+00:00",
    )
    connection.close()
    return result


def test_same_sentence_and_paragraph_are_unchanged(make_pdf, tmp_path):
    result = _compare(
        make_pdf,
        tmp_path,
        "Semester marksheets are accepted.",
        "Semester marksheets are accepted.",
        [["Semester marksheets are accepted."]],
    )

    assert (result["change_type"], result["status"]) == ("unchanged", "current")


def test_whitespace_and_line_break_changes_are_ignored(make_pdf, tmp_path):
    result = _compare(
        make_pdf,
        tmp_path,
        "Semester marksheets are accepted.",
        "Semester marksheets are accepted.",
        [["Semester   marksheets are\naccepted."]],
    )

    assert (result["change_type"], result["status"]) == ("unchanged", "current")


def test_end_of_line_hyphenation_is_ignored(make_pdf, tmp_path):
    result = _compare(
        make_pdf,
        tmp_path,
        "International marksheets are accepted.",
        "International marksheets are accepted.",
        [["Inter-\nnational marksheets are accepted."]],
    )

    assert (result["change_type"], result["status"]) == ("unchanged", "current")


def test_same_sentence_in_a_changed_paragraph_needs_review(make_pdf, tmp_path):
    result = _compare(
        make_pdf,
        tmp_path,
        "Semester marksheets are accepted. Upload them with the form.",
        "Semester marksheets are accepted.",
        [["Semester marksheets are accepted. Upload only consolidated marksheets."]],
    )

    assert (result["change_type"], result["status"]) == (
        "context_changed",
        "needs_review",
    )


def test_similar_edited_sentence_needs_review(make_pdf, tmp_path):
    result = _compare(
        make_pdf,
        tmp_path,
        "Individual semester marksheets are accepted.",
        "Individual semester marksheets are accepted.",
        [["Individual semester marksheets are permitted."]],
    )

    assert result["change_type"] == "sentence_changed"
    assert result["status"] == "needs_review"
    assert result["new_text"] == "Individual semester marksheets are permitted."


def test_adding_not_is_a_sentence_change(make_pdf, tmp_path):
    result = _compare(
        make_pdf,
        tmp_path,
        "Individual semester marksheets are accepted.",
        "Individual semester marksheets are accepted.",
        [["Individual semester marksheets are not accepted."]],
    )

    assert result["change_type"] == "sentence_changed"
    assert result["status"] == "needs_review"
    assert result["new_text"] == "Individual semester marksheets are not accepted."


def test_unrelated_updated_sentence_is_missing(make_pdf, tmp_path):
    result = _compare(
        make_pdf,
        tmp_path,
        "Semester marksheets are accepted.",
        "Semester marksheets are accepted.",
        [["Applications close on Friday."],
        ],
    )

    assert (result["change_type"], result["status"]) == (
        "sentence_missing",
        "needs_review",
    )
    assert result["new_text"] is None


def test_sentence_moved_to_another_page_is_found(make_pdf, tmp_path):
    result = _compare(
        make_pdf,
        tmp_path,
        "Semester marksheets are accepted.",
        "Semester marksheets are accepted.",
        [[], ["Semester marksheets are accepted."]],
    )

    assert (result["change_type"], result["status"]) == ("unchanged", "current")


def test_unreadable_document_makes_evidence_unavailable(make_pdf, tmp_path):
    connection, source, evidence = _save_evidence(
        make_pdf,
        tmp_path,
        "Semester marksheets are accepted.",
        "Semester marksheets are accepted.",
    )

    result = unreadable_result(evidence, detected_timestamp())

    assert (result["change_type"], result["status"]) == (
        "unreadable",
        "unavailable",
    )
    assert result["new_text"] is None
    connection.close()
