import json
import re
import sqlite3
from datetime import datetime, timezone
from difflib import SequenceMatcher

from app.services.document_processor import (
    ExtractedDocument,
    Paragraph,
    document_to_dict,
    normalize_text,
)


SIMILARITY_THRESHOLD = 0.6


def _sentences(paragraph: str) -> list[str]:
    return [
        normalize_text(sentence)
        for sentence in re.split(r"(?<=[.!?])\s+", paragraph)
        if normalize_text(sentence)
    ]


def _result(
    evidence: sqlite3.Row,
    change_type: str,
    status: str,
    new_text: str | None,
    new_context: str | None,
    message: str,
    detected_at: str,
) -> dict[str, object]:
    return {
        "evidence_id": evidence["id"],
        "change_type": change_type,
        "status": status,
        "old_text": evidence["sentence"],
        "new_text": new_text,
        "old_context": evidence["paragraph"],
        "new_context": new_context,
        "page": evidence["page"],
        "message": message,
        "detected_at": detected_at,
    }


def compare_evidence(
    evidence: sqlite3.Row,
    document: ExtractedDocument,
    detected_at: str,
) -> dict[str, object]:
    old_sentence = normalize_text(evidence["sentence"])
    old_paragraph = normalize_text(evidence["paragraph"])
    exact_matches: list[tuple[str, Paragraph]] = []
    candidates: list[tuple[float, str, Paragraph]] = []

    for paragraph in document.paragraphs:
        for sentence in _sentences(paragraph.text):
            if sentence == old_sentence:
                exact_matches.append((sentence, paragraph))
            else:
                similarity = SequenceMatcher(
                    None, old_sentence.casefold(), sentence.casefold()
                ).ratio()
                candidates.append((similarity, sentence, paragraph))

    same_context = next(
        (
            (sentence, paragraph)
            for sentence, paragraph in exact_matches
            if normalize_text(paragraph.text) == old_paragraph
        ),
        None,
    )
    if same_context is not None:
        sentence, paragraph = same_context
        return _result(
            evidence,
            "unchanged",
            "current",
            sentence,
            paragraph.text,
            "The sentence and its paragraph are unchanged.",
            detected_at,
        )

    if exact_matches:
        sentence, paragraph = exact_matches[0]
        return _result(
            evidence,
            "context_changed",
            "needs_review",
            sentence,
            paragraph.text,
            f"The paragraph around '{old_sentence}' has changed.",
            detected_at,
        )

    best_candidate = max(candidates, default=None, key=lambda candidate: candidate[0])
    if best_candidate is not None and best_candidate[0] >= SIMILARITY_THRESHOLD:
        _, sentence, paragraph = best_candidate
        return _result(
            evidence,
            "sentence_changed",
            "needs_review",
            sentence,
            paragraph.text,
            f"The sentence '{old_sentence}' has changed.",
            detected_at,
        )

    return _result(
        evidence,
        "sentence_missing",
        "needs_review",
        None,
        None,
        f"The sentence '{old_sentence}' was not found in the updated document.",
        detected_at,
    )


def unreadable_result(
    evidence: sqlite3.Row, detected_at: str
) -> dict[str, object]:
    return _result(
        evidence,
        "unreadable",
        "unavailable",
        None,
        None,
        "The updated PDF could not be read, so this evidence is unavailable.",
        detected_at,
    )


def get_source_evidence(
    connection: sqlite3.Connection, source_id: int
) -> tuple[sqlite3.Row, list[sqlite3.Row]]:
    source = connection.execute(
        "SELECT * FROM sources WHERE id = ?", (source_id,)
    ).fetchone()
    if source is None:
        raise LookupError(f"Source {source_id} was not found.")
    evidence = connection.execute(
        "SELECT * FROM evidence WHERE source_id = ? ORDER BY id", (source_id,)
    ).fetchall()
    return source, evidence


def update_source_version(
    connection: sqlite3.Connection,
    source: sqlite3.Row,
    content_hash: str,
    document: ExtractedDocument,
) -> int:
    version = source["version"] + 1
    connection.execute(
        """
        UPDATE sources
        SET content_hash = ?, version = ?, document_json = ?
        WHERE id = ?
        """,
        (content_hash, version, str(document_to_json(document)), source["id"]),
    )
    connection.commit()
    return version


def document_to_json(document: ExtractedDocument) -> str:
    return json.dumps(document_to_dict(document))


def detected_timestamp() -> str:
    return datetime.now(timezone.utc).isoformat()
