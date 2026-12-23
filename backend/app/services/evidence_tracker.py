import json
import re
import sqlite3
from datetime import datetime, timezone

from app.services.document_processor import (
    ExtractedDocument,
    document_to_dict,
    normalize_text,
)


class SourceNotFoundError(LookupError):
    pass


class EvidenceSentenceNotFoundError(ValueError):
    pass


def store_source(
    connection: sqlite3.Connection,
    filename: str,
    content_hash: str,
    document: ExtractedDocument,
) -> sqlite3.Row:
    cursor = connection.execute(
        """
        INSERT INTO sources (filename, content_hash, version, document_json, created_at)
        VALUES (?, ?, 1, ?, ?)
        """,
        (
            filename,
            content_hash,
            json.dumps(document_to_dict(document)),
            datetime.now(timezone.utc).isoformat(),
        ),
    )
    connection.commit()
    return connection.execute(
        "SELECT * FROM sources WHERE id = ?", (cursor.lastrowid,)
    ).fetchone()


def save_evidence(
    connection: sqlite3.Connection, source_id: int, sentence: str
) -> sqlite3.Row:
    source = connection.execute(
        "SELECT document_json FROM sources WHERE id = ?", (source_id,)
    ).fetchone()
    if source is None:
        raise SourceNotFoundError(f"Source {source_id} was not found.")

    normalized_sentence = normalize_text(sentence)
    if not normalized_sentence:
        raise EvidenceSentenceNotFoundError("Enter the exact supporting sentence.")

    document = json.loads(source["document_json"])
    for page in document["pages"]:
        for paragraph in page["paragraphs"]:
            sentences = re.split(r"(?<=[.!?])\s+", paragraph)
            if any(normalize_text(candidate) == normalized_sentence for candidate in sentences):
                cursor = connection.execute(
                    """
                    INSERT INTO evidence (source_id, sentence, paragraph, page)
                    VALUES (?, ?, ?, ?)
                    """,
                    (source_id, normalized_sentence, paragraph, page["page"]),
                )
                connection.commit()
                return connection.execute(
                    "SELECT * FROM evidence WHERE id = ?", (cursor.lastrowid,)
                ).fetchone()

    raise EvidenceSentenceNotFoundError(
        "The exact sentence was not found in the source document."
    )
