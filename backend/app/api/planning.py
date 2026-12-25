import json
import sqlite3
from datetime import date

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

from app.db import connect, set_status
from app.services.evidence_tracker import save_evidence, SourceNotFoundError, EvidenceSentenceNotFoundError
from app.models import ApplicationCreate, RequirementReview
from app.services.timing import timing_result
from app.services.search_notices import search_notices
from app.services.public_source import SourceFetchError
from app.services.ai_extraction import select_candidates, ExtractionUnavailable

router = APIRouter()

class ApplicationLink(BaseModel):
    application_id: int
    fallback_prep_days: int | None = Field(default=None, ge=0)
    application_days: int | None = Field(default=None, ge=0)

class RequirementUpdate(BaseModel):
    description: str = Field(min_length=1)

class RequirementCreate(BaseModel):
    evidence_id: int
    application_id: int
    description: str = Field(min_length=1)
    fallback_prep_days: int | None = Field(default=None, ge=0)
    application_days: int | None = Field(default=None, ge=0)

class ReviewedCandidate(BaseModel):
    application_id: int
    sentence: str = Field(min_length=1)
    description: str = Field(min_length=1)
    reviewed_by_user: bool

@router.post('/sources/{source_id}/reviewed-requirements', status_code=201)
def save_reviewed_candidate(source_id: int, data: ReviewedCandidate, request: Request):
    if not data.description.strip():
        raise HTTPException(422, "Requirement description cannot be blank")
    if not data.reviewed_by_user:
        raise HTTPException(400, 'Review is required before adding a requirement')
    with connect(request.app.state.db_path) as db:
        if not db.execute('SELECT id FROM applications WHERE id = ?', (data.application_id,)).fetchone():
            raise HTTPException(404, 'Application not found')
        try:
            evidence = save_evidence(db, source_id, data.sentence)
        except SourceNotFoundError as exc:
            raise HTTPException(404, str(exc)) from exc
        except EvidenceSentenceNotFoundError as exc:
            raise HTTPException(422, str(exc)) from exc
        cursor = db.execute("INSERT INTO requirements (description, status, reviewed_by_user, evidence_id) VALUES (?, 'confirmed', 1, ?)", (data.description.strip(), evidence['id']))
        db.execute('INSERT INTO application_requirements (application_id, requirement_id) VALUES (?, ?)', (data.application_id, cursor.lastrowid))
        return {'id': cursor.lastrowid, 'evidence_id': evidence['id'], 'status': 'confirmed'}

@router.get('/health')
def health():
    return {'status': 'ok'}

@router.get('/applications')
def applications(request: Request):
    with connect(request.app.state.db_path) as db:
        return [dict(row) for row in db.execute('SELECT * FROM applications ORDER BY id')]

@router.get('/applications/{application_id}/discover-sources')
def discover_sources(application_id: int, request: Request):
    with connect(request.app.state.db_path) as db:
        app = db.execute('SELECT name, organization FROM applications WHERE id=?', (application_id,)).fetchone()
        if not app:
            raise HTTPException(404, 'Application not found')
    try:
        results = search_notices(app['organization'], app['name'])
    except SourceFetchError as exc:
        raise HTTPException(503, f'Search unavailable: {exc}') from exc
    model = None
    selected = {}
    if results:
        try:
            model, selected = select_candidates([{'sentence': r['title'], 'context': f"Search result for {app['organization']} {app['name']}: {r['url']}"} for r in results])
        except ExtractionUnavailable:
            pass
    return {'results': [{**result, 'ai_suggested': i in selected} for i, result in enumerate(results)], 'model': model}

@router.post('/applications', status_code=201)
def create_application(data: ApplicationCreate, request: Request):
    with connect(request.app.state.db_path) as db:
        cursor = db.execute('INSERT INTO applications (name, organization, deadline, timezone) VALUES (?, ?, ?, ?)', (data.name, data.organization, data.deadline.isoformat(), data.timezone))
        return dict(db.execute('SELECT * FROM applications WHERE id = ?', (cursor.lastrowid,)).fetchone())

@router.put('/applications/{application_id}')
def update_application(application_id: int, data: ApplicationCreate, request: Request):
    with connect(request.app.state.db_path) as db:
        cursor = db.execute('UPDATE applications SET name=?, organization=?, deadline=?, timezone=? WHERE id=?', (data.name, data.organization, data.deadline.isoformat(), data.timezone, application_id))
        if not cursor.rowcount:
            raise HTTPException(404, 'Application not found')
        return dict(db.execute('SELECT * FROM applications WHERE id=?', (application_id,)).fetchone())

@router.get('/requirements')
def requirements(request: Request):
    with connect(request.app.state.db_path) as db:
        return [dict(row) for row in db.execute('SELECT r.*, a.name AS application_name, a.id AS application_id, ar.fallback_prep_days, ar.application_days, e.source_id, s.source_url, s.filename AS source_filename, e.sentence AS evidence_sentence, e.paragraph AS evidence_context, e.page AS evidence_page FROM requirements r JOIN application_requirements ar ON ar.requirement_id=r.id JOIN applications a ON a.id=ar.application_id LEFT JOIN evidence e ON e.id=r.evidence_id LEFT JOIN sources s ON s.id=e.source_id ORDER BY r.id DESC')]

@router.post('/requirements', status_code=201)
def create_requirement(data: RequirementCreate, request: Request):
    with connect(request.app.state.db_path) as db:
        evidence = db.execute('SELECT id FROM evidence WHERE id = ?', (data.evidence_id,)).fetchone()
        if not evidence:
            raise HTTPException(404, 'Evidence not found')
        if not db.execute('SELECT id FROM applications WHERE id = ?', (data.application_id,)).fetchone():
            raise HTTPException(404, 'Application not found')
        cursor = db.execute("INSERT INTO requirements (description, status, reviewed_by_user, evidence_id) VALUES (?, 'unknown', 0, ?)", (data.description, data.evidence_id))
        db.execute('INSERT INTO application_requirements (application_id, requirement_id, fallback_prep_days, application_days) VALUES (?, ?, ?, ?)', (data.application_id, cursor.lastrowid, data.fallback_prep_days, data.application_days))
        return {'id': cursor.lastrowid, 'status': 'unknown'}

@router.post('/requirements/{requirement_id}/applications', status_code=201)
def link_application(requirement_id: int, data: ApplicationLink, request: Request):
    with connect(request.app.state.db_path) as db:
        if not db.execute('SELECT id FROM requirements WHERE id = ?', (requirement_id,)).fetchone():
            raise HTTPException(404, 'Requirement not found')
        if not db.execute('SELECT id FROM applications WHERE id = ?', (data.application_id,)).fetchone():
            raise HTTPException(404, 'Application not found')
        try:
            db.execute('INSERT INTO application_requirements (application_id, requirement_id, fallback_prep_days, application_days) VALUES (?, ?, ?, ?)', (data.application_id, requirement_id, data.fallback_prep_days, data.application_days))
        except sqlite3.IntegrityError as exc:
            raise HTTPException(409, 'Application is already linked to this requirement') from exc
        return {'requirement_id': requirement_id, 'application_id': data.application_id}

@router.put('/requirements/{requirement_id}/applications/{application_id}')
def update_assumptions(requirement_id: int, application_id: int, data: ApplicationLink, request: Request):
    if application_id != data.application_id:
        raise HTTPException(400, 'Application ID does not match')
    with connect(request.app.state.db_path) as db:
        cursor = db.execute('UPDATE application_requirements SET fallback_prep_days=?, application_days=? WHERE requirement_id=? AND application_id=?', (data.fallback_prep_days, data.application_days, requirement_id, application_id))
        if not cursor.rowcount:
            raise HTTPException(404, 'Application requirement link not found')
        return {'application_id': application_id, 'requirement_id': requirement_id}

@router.put('/requirements/{requirement_id}')
def update_requirement(requirement_id: int, data: RequirementUpdate, request: Request):
    with connect(request.app.state.db_path) as db:
        cursor = db.execute("UPDATE requirements SET description=?, status='needs_review', reviewed_by_user=0 WHERE id=?", (data.description, requirement_id))
        if not cursor.rowcount:
            raise HTTPException(404, 'Requirement not found')
        return dict(db.execute('SELECT * FROM requirements WHERE id=?', (requirement_id,)).fetchone())

@router.patch('/requirements/{requirement_id}')
def review(requirement_id: int, data: RequirementReview, request: Request):
    try:
        return set_status(requirement_id, data.status, data.reviewed_by_user, request.app.state.db_path)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    except LookupError as exc:
        raise HTTPException(404, str(exc)) from exc

@router.get('/changes')
def changes(request: Request):
    with connect(request.app.state.db_path) as db:
        linked = {}
        for row in db.execute('SELECT r.id, r.evidence_id, r.description, a.id AS application_id, a.name AS application_name FROM requirements r JOIN application_requirements ar ON ar.requirement_id=r.id JOIN applications a ON a.id=ar.application_id'):
            linked.setdefault(row['evidence_id'], []).append(dict(row))
        return [{'id': row['id'], 'source_id': row['source_id'], 'filename': row['filename'], 'source_url': row['source_url'], **json.loads(row['result_json']), 'requirements': linked.get(row['evidence_id'], [])} for row in db.execute('SELECT c.*, s.filename, s.source_url FROM change_events c LEFT JOIN sources s ON s.id=c.source_id ORDER BY c.id DESC LIMIT 500')]

@router.delete('/applications/{application_id}/plans/{requirement_id}')
def hide_plan(application_id: int, requirement_id: int, request: Request):
    with connect(request.app.state.db_path) as db:
        if not db.execute('SELECT 1 FROM application_requirements WHERE application_id=? AND requirement_id=?',(application_id,requirement_id)).fetchone():
            raise HTTPException(404, 'Plan not found')
        db.execute('INSERT OR IGNORE INTO hidden_plans VALUES (?,?)',(application_id,requirement_id))
        return {'hidden': True}

@router.post('/applications/{application_id}/plans/restore')
def restore_plans(application_id: int, request: Request):
    with connect(request.app.state.db_path) as db:
        db.execute('DELETE FROM hidden_plans WHERE application_id=?',(application_id,))
        return {'restored': True}

@router.get('/applications/{application_id}/plans')
def plans(application_id: int, request: Request, today: date | None = None):
    with connect(request.app.state.db_path) as db:
        app = db.execute('SELECT * FROM applications WHERE id = ?', (application_id,)).fetchone()
        if not app:
            raise HTTPException(404, 'Application not found')
        rows = db.execute('SELECT r.*, ar.fallback_prep_days, ar.application_days FROM requirements r JOIN application_requirements ar ON r.id=ar.requirement_id WHERE ar.application_id=? AND NOT EXISTS (SELECT 1 FROM hidden_plans h WHERE h.application_id=ar.application_id AND h.requirement_id=r.id)', (application_id,)).fetchall()
        result = []
        for row in rows:
            timing = timing_result(date.fromisoformat(app['deadline']), row['fallback_prep_days'], row['application_days'], 0, today or date.today()).model_dump(mode='json')
            condition = 'accepted' if row['status'] == 'confirmed' else 'rejected' if row['status'] == 'rejected' else 'unknown'
            result.append({'requirement_id': row['id'], 'requirement': row['description'], 'status': row['status'], 'timing': timing, 'question_draft': f"Dear {app['organization']}, could you clarify the current requirement: {row['description']}?", 'options': [{'condition': 'accepted', 'active': condition == 'accepted', 'action': 'Proceed only if current evidence confirms this condition.'}, {'condition': 'rejected', 'active': condition == 'rejected', 'action': 'Review alternative steps with the organization.'}, {'condition': 'unknown', 'active': condition == 'unknown', 'action': 'Review the current notice and ask for clarification.'}]})
        return result
