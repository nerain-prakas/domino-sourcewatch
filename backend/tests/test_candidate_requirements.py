from fastapi.testclient import TestClient
from app.main import create_app


def test_candidate_review_preserves_evidence_and_connects_plan(make_pdf, tmp_path):
    client = TestClient(create_app(tmp_path / 'candidates.db'))
    app = client.post('/applications', json={'name':'Fellowship', 'organization':'Office', 'deadline':'2035-07-20', 'timezone':'UTC'}).json()
    pdf = make_pdf([['Applicants must submit a transcript. Applications close on July 20.']])
    source = client.post('/sources', files={'file':('notice.pdf', pdf, 'application/pdf')}).json()
    candidate = client.get(f"/sources/{source['id']}/candidates").json()[0]
    assert candidate['suggested'] and candidate['page'] == 1 and 'Applications close' in candidate['context']
    assert client.get(f"/applications/{app['id']}/plans").json() == []
    review = {'application_id':app['id'], 'sentence':candidate['sentence'], 'description':'A transcript is required', 'reviewed_by_user':False}
    assert client.post(f"/sources/{source['id']}/reviewed-requirements", json=review).status_code == 400
    assert client.get('/requirements').json() == []
    review['reviewed_by_user'] = True
    assert client.post(f"/sources/{source['id']}/reviewed-requirements", json=review).status_code == 201
    requirement = client.get('/requirements').json()[0]
    assert requirement['description'] == 'A transcript is required'
    assert requirement['evidence_sentence'] == candidate['sentence']
    assert requirement['evidence_context'] == candidate['context']
    assert client.get(f"/applications/{app['id']}/plans").json()[0]['status'] == 'confirmed'
    changed = make_pdf([['Applicants must submit a degree certificate. Applications close on July 20.']])
    result = client.post(f"/sources/{source['id']}/compare", files={'file':('updated.pdf', changed, 'application/pdf')}).json()
    assert result[0]['status'] == 'needs_review'
    assert client.get('/requirements').json()[0]['status'] == 'needs_review'


def test_unmatched_text_remains_visible_and_invented_evidence_rejected(make_pdf, tmp_path):
    client = TestClient(create_app(tmp_path / 'unmatched.db'))
    app = client.post('/applications', json={'name':'A','organization':'B','deadline':'2035-01-01','timezone':'UTC'}).json()
    pdf = make_pdf([['Welcome to the program.']])
    source = client.post('/sources', files={'file':('notice.pdf',pdf,'application/pdf')}).json()
    assert client.get(f"/sources/{source['id']}/candidates").json()[0]['suggested'] is False
    review = {'application_id':app['id'], 'sentence':'Invented text.', 'description':'X', 'reviewed_by_user':True}
    assert client.post(f"/sources/{source['id']}/reviewed-requirements", json=review).status_code == 422
    assert client.get('/requirements').json() == []
    assert client.get('/sources/999/candidates').status_code == 404
