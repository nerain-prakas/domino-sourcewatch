import json
from fastapi.testclient import TestClient
from app.main import create_app


def test_linked_notice_review_and_check_without_storing_document(make_pdf, tmp_path, monkeypatch):
    from app.api import sources
    from app.services import evidence_tracker
    first = make_pdf([['Applicants must submit a transcript. Other material.']])
    second = make_pdf([['Applicants must submit a degree certificate. Other material.']])
    payload = {'pdf': first}
    monkeypatch.setattr(sources, 'fetch_public_pdf', lambda url: payload['pdf'])
    monkeypatch.setattr(evidence_tracker, 'fetch_public_pdf', lambda url: payload['pdf'])
    monkeypatch.setattr(sources, 'select_candidates', lambda items: ('test-model', {0:'A transcript is required'}))
    client = TestClient(create_app(tmp_path / 'linked.db'))
    app = client.post('/applications', json={'name':'Example','organization':'Office','deadline':'2035-01-01','timezone':'UTC'}).json()
    url = 'https://example.com/notice.pdf'
    assert client.post('/linked-sources', json={'url':url, 'confirmed_official':False}).status_code == 400
    source = client.post('/linked-sources', json={'url':url, 'confirmed_official':True}).json()
    result = client.get(f"/sources/{source['id']}/ai-candidates").json()
    candidate = result['candidates'][0]
    assert candidate['description'] == 'A transcript is required'
    assert client.get(f"/applications/{app['id']}/plans").json() == []
    review = {'application_id':app['id'], 'sentence':candidate['sentence'], 'description':candidate['description'], 'reviewed_by_user':True}
    assert client.post(f"/sources/{source['id']}/reviewed-requirements", json=review).status_code == 201
    from app.db import connect
    with connect(client.app.state.db_path) as db:
        row = db.execute('SELECT source_url, document_json FROM sources WHERE id=?', (source['id'],)).fetchone()
        assert row['source_url'] == url and json.loads(row['document_json']) == {'pages': []}
    payload['pdf'] = second
    result = client.post(f"/sources/{source['id']}/check-link").json()
    assert result[0]['status'] == 'needs_review'
    assert client.get('/requirements').json()[0]['status'] == 'needs_review'
    with connect(client.app.state.db_path) as db:
        assert json.loads(db.execute('SELECT document_json FROM sources WHERE id=?', (source['id'],)).fetchone()[0]) == {'pages': []}


def test_ai_failure_is_visible_and_changed_source_must_be_rescanned(make_pdf, tmp_path, monkeypatch):
    from app.api import sources
    from app.services import evidence_tracker
    from app.services.ai_extraction import ExtractionUnavailable
    payload = {'pdf':make_pdf([['Applicants must submit a transcript.']])}
    monkeypatch.setattr(sources, 'fetch_public_pdf', lambda url: payload['pdf'])
    monkeypatch.setattr(evidence_tracker, 'fetch_public_pdf', lambda url: payload['pdf'])
    def fail(items): raise ExtractionUnavailable('Model unavailable')
    monkeypatch.setattr(sources, 'select_candidates', fail)
    client = TestClient(create_app(tmp_path / 'changed.db'))
    app = client.post('/applications', json={'name':'A','organization':'B','deadline':'2035-01-01','timezone':'UTC'}).json()
    source = client.post('/linked-sources', json={'url':'https://example.com/notice.pdf','confirmed_official':True}).json()
    assert client.get(f"/sources/{source['id']}/ai-candidates").status_code == 503
    payload['pdf'] = make_pdf([['Applicants must submit a degree certificate.']])
    assert client.get(f"/sources/{source['id']}/candidates").status_code == 409
    review = {'application_id':app['id'],'sentence':'Applicants must submit a transcript.','description':'Transcript required','reviewed_by_user':True}
    assert client.post(f"/sources/{source['id']}/reviewed-requirements", json=review).status_code == 422


def test_automatic_checks_do_not_reopen_review_for_unchanged_source(make_pdf, tmp_path, monkeypatch):
    from app.api import sources
    from app.services import evidence_tracker
    from app.services.monitor import check_tracked_sources
    content = {'data':make_pdf([['Applicants must submit a transcript.']])}
    monkeypatch.setattr(sources, 'fetch_public_pdf', lambda url: content['data'])
    monkeypatch.setattr(evidence_tracker, 'fetch_public_pdf', lambda url: content['data'])
    path = tmp_path / 'monitor.db'
    client = TestClient(create_app(path))
    app = client.post('/applications', json={'name':'A','organization':'B','deadline':'2035-01-01','timezone':'UTC'}).json()
    source = client.post('/linked-sources', json={'url':'https://example.com/notice.pdf','confirmed_official':True}).json()
    review = {'application_id':app['id'],'sentence':'Applicants must submit a transcript.','description':'Transcript required','reviewed_by_user':True}
    requirement = client.post(f"/sources/{source['id']}/reviewed-requirements", json=review).json()
    content['data'] = make_pdf([['Applicants must submit a diploma.']])
    check_tracked_sources(path)
    assert client.get('/requirements').json()[0]['status'] == 'needs_review'
    client.patch(f"/requirements/{requirement['id']}", json={'status':'confirmed','reviewed_by_user':True})
    check_tracked_sources(path)
    assert client.get('/requirements').json()[0]['status'] == 'confirmed'
    assert client.get('/monitoring').json()[0]['outcome'] == 'checked'
