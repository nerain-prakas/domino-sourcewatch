import hashlib
import json
import sqlite3
from collections.abc import Iterator
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile
from pydantic import BaseModel, Field

from app.database import DEFAULT_DATABASE_PATH, connect_database
from app.services.change_comparator import (
    compare_evidence,
    detected_timestamp,
    get_source_evidence,
    unreadable_result,
    update_source_version,
)
from app.services.document_processor import (
    DocumentUnreadableError,
    document_to_dict,
    extract_document,
)
from app.services.evidence_tracker import (
    EvidenceSentenceNotFoundError,
    SourceNotFoundError,
    save_evidence,
    store_source,
)


router = APIRouter()


class EvidenceRequest(BaseModel):
    sentence: str = Field(min_length=1)


def get_database(request: Request) -> Iterator[sqlite3.Connection]:
    database_path: str | Path = getattr(
        request.app.state, "database_path", DEFAULT_DATABASE_PATH
    )
    connection = connect_database(database_path)
    try:
        yield connection
    finally:
        connection.close()


@router.post("/sources", status_code=201)
async def create_source(
    file: UploadFile = File(...),
    connection: sqlite3.Connection = Depends(get_database),
) -> dict[str, object]:
    pdf_bytes = await file.read()
    try:
        document = extract_document(pdf_bytes)
    except DocumentUnreadableError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    source = store_source(
        connection,
        file.filename or "upload.pdf",
        hashlib.sha256(pdf_bytes).hexdigest(),
        document,
    )
    return {
        "id": source["id"],
        "filename": source["filename"],
        "content_hash": source["content_hash"],
        "version": source["version"],
        **document_to_dict(document),
    }


@router.post("/sources/{source_id}/evidence", status_code=201)
def create_evidence(
    source_id: int,
    request_body: EvidenceRequest,
    connection: sqlite3.Connection = Depends(get_database),
) -> dict[str, object]:
    try:
        evidence = save_evidence(connection, source_id, request_body.sentence)
    except SourceNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except EvidenceSentenceNotFoundError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return {
        "evidence_id": evidence["id"],
        "source_id": evidence["source_id"],
        "sentence": evidence["sentence"],
        "paragraph": evidence["paragraph"],
        "page": evidence["page"],
    }


@router.post("/sources/{source_id}/compare")
async def compare_source(
    source_id: int,
    file: UploadFile = File(...),
    connection: sqlite3.Connection = Depends(get_database),
) -> list[dict[str, object]]:
    try:
        source, evidence_items = get_source_evidence(connection, source_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    detected_at = detected_timestamp()
    pdf_bytes = await file.read()
    try:
        document = extract_document(pdf_bytes)
    except DocumentUnreadableError:
        return [
            unreadable_result(evidence, detected_at) for evidence in evidence_items
        ]

    results = [
        compare_evidence(evidence, document, detected_at)
        for evidence in evidence_items
    ]
    update_source_version(
        connection, source, hashlib.sha256(pdf_bytes).hexdigest(), document
    )
    return results
