import hashlib
import json
import re
import sqlite3
from collections.abc import Iterator
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile
from pydantic import BaseModel, Field

from app.database import DEFAULT_DATABASE_PATH, connect_database
from app.services.ai_extraction import select_candidates, ExtractionUnavailable
from app.services.public_source import fetch_public_pdf, SourceFetchError
from datetime import datetime, timezone
from app.services.linked_notice import read_linked_notice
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
    extract_notice,
    normalize_text,
)
from app.services.evidence_tracker import (
    EvidenceSentenceNotFoundError,
    SourceNotFoundError,
    save_evidence,
    store_source,
)


router = APIRouter()


class LinkedSourceRequest(BaseModel):
    url: str = Field(min_length=1, max_length=2048)
    confirmed_official: bool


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


def save_uploaded_file(connection, source_id, filename, content):
    database_file=connection.execute('PRAGMA database_list').fetchone()[2]
    if not database_file: return
    source=connection.execute('SELECT version FROM sources WHERE id=?',(source_id,)).fetchone()
    folder=Path(database_file).parent/'documents'
    folder.mkdir(exist_ok=True)
    suffix=Path(filename or '').suffix.lower()
    if suffix not in {'.pdf','.png','.jpg','.jpeg','.gif','.webp','.html','.htm'}: suffix='.bin'
    (folder/f"source-{source_id}-v{source['version']}{suffix}").write_bytes(content)


@router.post("/sources", status_code=201)
async def create_source(
    file: UploadFile = File(...),
    connection: sqlite3.Connection = Depends(get_database),
) -> dict[str, object]:
    pdf_bytes = await file.read()
    try:
        document = extract_notice(pdf_bytes)
    except DocumentUnreadableError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    source = store_source(
        connection,
        file.filename or "upload.pdf",
        hashlib.sha256(pdf_bytes).hexdigest(),
        document,
    )
    save_uploaded_file(connection, source["id"], file.filename, pdf_bytes)
    return {
        "id": source["id"],
        "filename": source["filename"],
        "content_hash": source["content_hash"],
        "version": source["version"],
        **document_to_dict(document),
    }


@router.post("/linked-sources", status_code=201)
def create_linked_source(body: LinkedSourceRequest, connection: sqlite3.Connection = Depends(get_database)):
    if not body.confirmed_official:
        raise HTTPException(400, "Confirm that this is the correct official notice.")
    try:
        digest, document, images = read_linked_notice(body.url, fetch_public_pdf)
    except (SourceFetchError, DocumentUnreadableError) as exc:
        raise HTTPException(422, str(exc)) from exc
    cursor = connection.execute("INSERT INTO sources (filename, content_hash, version, document_json, created_at, source_url) VALUES (?, ?, 1, ?, ?, ?)", (body.url, digest, '{"pages": []}', datetime.now(timezone.utc).isoformat(), body.url))
    connection.commit()
    return {"id": cursor.lastrowid, "filename": body.url, "source_url": body.url, "images": images}


def record_check(connection, source_id, outcome, message):
    connection.execute("INSERT INTO source_checks (source_id, checked_at, outcome, message) VALUES (?, ?, ?, ?) ON CONFLICT(source_id) DO UPDATE SET checked_at=excluded.checked_at, outcome=excluded.outcome, message=excluded.message", (source_id, detected_timestamp(), outcome, message))
    connection.commit()


@router.post("/sources/{source_id}/check-link")
def check_link(source_id: int, connection: sqlite3.Connection = Depends(get_database)):
    try:
        source, evidence = get_source_evidence(connection, source_id)
    except LookupError as exc:
        raise HTTPException(404, str(exc)) from exc
    if not source['source_url']:
        raise HTTPException(400, "This source has no tracked link.")
    detected_at = detected_timestamp()
    try:
        digest, document, images = read_linked_notice(source['source_url'], fetch_public_pdf)
    except (SourceFetchError, DocumentUnreadableError) as exc:
        results = [unreadable_result(item, detected_at) for item in evidence]
        save_changes(connection, source_id, results)
        record_check(connection, source_id, 'unavailable', str(exc))
        return results
    last = connection.execute('SELECT outcome FROM source_checks WHERE source_id=?', (source_id,)).fetchone()
    checked_ids = {row['evidence_id'] for row in connection.execute('SELECT DISTINCT evidence_id FROM change_events WHERE source_id=?', (source_id,))}
    if digest == source['content_hash'] and last and last['outcome'] != 'unavailable' and all(item['id'] in checked_ids for item in evidence):
        record_check(connection, source_id, 'checked', 'The source has not changed since the previous check.')
        return [json.loads(row['result_json']) for row in connection.execute('SELECT result_json FROM change_events WHERE id IN (SELECT MAX(id) FROM change_events WHERE source_id=? GROUP BY evidence_id)', (source_id,))]
    results = [compare_evidence(item, document, detected_at) for item in evidence]
    if last and last['outcome'] == 'unavailable':
        for result in results:
            if result['status'] == 'current':
                result['status'] = 'needs_review'
                result['message'] = 'Source access was restored; review the current evidence.'
    save_changes(connection, source_id, results)
    connection.execute('UPDATE sources SET content_hash=?, version=version+1 WHERE id=?', (digest, source_id))
    record_check(connection, source_id, 'checked', 'Source checked; review any changed evidence.')
    return results


@router.get("/monitoring")
def monitoring(connection: sqlite3.Connection = Depends(get_database)):
    return [dict(row) for row in connection.execute("SELECT s.id, s.source_url, c.checked_at, c.outcome, c.message FROM sources s LEFT JOIN source_checks c ON c.source_id=s.id WHERE s.source_url IS NOT NULL AND EXISTS (SELECT 1 FROM evidence e JOIN requirements r ON r.evidence_id=e.id WHERE e.source_id=s.id) ORDER BY s.id DESC")]


@router.get("/sources/{source_id}/candidates")
def requirement_candidates(source_id: int, connection: sqlite3.Connection = Depends(get_database)):
    source = connection.execute("SELECT document_json, source_url, content_hash FROM sources WHERE id = ?", (source_id,)).fetchone()
    if source is None:
        raise HTTPException(status_code=404, detail="Source not found")
    if source['source_url']:
        try:
            digest, notice, images = read_linked_notice(source['source_url'], fetch_public_pdf)
            if digest != source['content_hash']:
                raise HTTPException(409, 'The notice changed since it was selected. Start a new scan.')
            document = document_to_dict(notice)
        except (SourceFetchError, DocumentUnreadableError) as exc:
            raise HTTPException(422, str(exc)) from exc
    else:
        document = json.loads(source["document_json"])
    candidates = []
    pattern = re.compile(r"\b(must|required|requirement|eligible|eligibility|deadline|submit|provide|accepted|accepts|shall|need(?:s|ed)?|application|applicants?|documents?|marksheets?|due|before|by)\b", re.I)
    for page in document["pages"]:
        for paragraph in page["paragraphs"]:
            for sentence in re.split(r"(?<=[.!?])\s+", paragraph):
                sentence = normalize_text(sentence)
                if sentence:
                    candidates.append({"sentence": sentence, "context": paragraph, "page": page["page"], "suggested": bool(pattern.search(sentence))})
    return candidates


@router.get("/sources/{source_id}/ai-candidates")
def ai_requirement_candidates(source_id: int, connection: sqlite3.Connection = Depends(get_database)):
    candidates = requirement_candidates(source_id, connection)
    try:
        model, selected = select_candidates(candidates)
    except ExtractionUnavailable as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return {"model": model, "candidates": [{**candidate, "suggested": i in selected, "description": selected.get(i, candidate["sentence"])} for i, candidate in enumerate(candidates)]}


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

    if source["source_url"]:
        raise HTTPException(400, "Use the linked-source check for this notice.")
    detected_at = detected_timestamp()
    pdf_bytes = await file.read()
    try:
        document = extract_notice(pdf_bytes)
    except DocumentUnreadableError:
        results = [unreadable_result(evidence, detected_at) for evidence in evidence_items]
        save_changes(connection, source_id, results)
        return results

    results = [
        compare_evidence(evidence, document, detected_at)
        for evidence in evidence_items
    ]
    save_changes(connection, source_id, results)
    update_source_version(
        connection, source, hashlib.sha256(pdf_bytes).hexdigest(), document
    )
    save_uploaded_file(connection, source_id, file.filename, pdf_bytes)
    return results


def save_changes(connection, source_id, results):
    for result in results:
        if result["status"] in ("needs_review", "unavailable"):
            connection.execute("UPDATE requirements SET status = ?, reviewed_by_user = 0 WHERE evidence_id = ?", (result["status"], result["evidence_id"]))
        connection.execute("INSERT INTO change_events (source_id, evidence_id, result_json, detected_at) VALUES (?, ?, ?, ?)", (source_id, result["evidence_id"], json.dumps(result), result["detected_at"]))
    connection.commit()
