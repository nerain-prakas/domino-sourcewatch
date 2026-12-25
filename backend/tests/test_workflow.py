from fastapi.testclient import TestClient
from app.main import create_app


def test_comparison_updates_linked_requirement_and_plan(make_pdf, tmp_path):
    client = TestClient(create_app(tmp_path / 'workflow.db'))
    app = client.post('/applications', json={'name': 'Example', 'organization': 'Office', 'deadline': '2035-07-20', 'timezone': 'UTC'}).json()
    original = make_pdf([['Semester marksheets are accepted.']])
    source = client.post('/sources', files={'file': ('original.pdf', original, 'application/pdf')}).json()
    evidence = client.post(f"/sources/{source['id']}/evidence", json={'sentence': 'Semester marksheets are accepted.'}).json()
    requirement = client.post('/requirements', json={'application_id': app['id'], 'evidence_id': evidence['evidence_id'], 'description': evidence['sentence'], 'fallback_prep_days': 5, 'application_days': 1}).json()
    assert client.patch(f"/requirements/{requirement['id']}", json={'status': 'confirmed', 'reviewed_by_user': False}).status_code == 400
    assert client.patch(f"/requirements/{requirement['id']}", json={'status': 'confirmed', 'reviewed_by_user': True}).status_code == 200
    updated = make_pdf([['Semester marksheets are not accepted.']])
    result = client.post(f"/sources/{source['id']}/compare", files={'file': ('updated.pdf', updated, 'application/pdf')}).json()[0]
    assert result['status'] == 'needs_review'
    assert client.get('/requirements').json()[0]['status'] == 'needs_review'
    plan = client.get(f"/applications/{app['id']}/plans?today=2035-07-01").json()[0]
    assert plan['timing']['date'] == '2035-07-14'
    assert next(option for option in plan['options'] if option['condition'] == 'unknown')['active']
    event = client.get('/changes').json()[0]
    assert event['evidence_id'] == evidence['evidence_id']
    assert event['source_id'] == source['id']
    assert event['filename'] == 'original.pdf'
    assert (tmp_path / 'documents' / f"source-{source['id']}-v1.pdf").read_bytes() == original
    assert (tmp_path / 'documents' / f"source-{source['id']}-v2.pdf").read_bytes() == updated


def test_shared_requirement_and_repeated_comparison(make_pdf, tmp_path):
    client = TestClient(create_app(tmp_path / 'shared.db'))
    def create_app_record(name):
        return client.post('/applications', json={'name': name, 'organization': 'Office', 'deadline': '2035-07-20', 'timezone': 'UTC'}).json()
    first, second = create_app_record('First'), create_app_record('Second')
    source = client.post('/sources', files={'file': ('original.pdf', make_pdf([['Documents are accepted.']]), 'application/pdf')}).json()
    evidence = client.post(f"/sources/{source['id']}/evidence", json={'sentence': 'Documents are accepted.'}).json()
    requirement = client.post('/requirements', json={'application_id': first['id'], 'evidence_id': evidence['evidence_id'], 'description': evidence['sentence']}).json()
    link = {'application_id': second['id']}
    assert client.post(f"/requirements/{requirement['id']}/applications", json=link).status_code == 201
    assert client.post(f"/requirements/{requirement['id']}/applications", json=link).status_code == 409
    for filename, content, expected in [('broken.pdf', b'bad', 'unavailable'), ('updated.pdf', make_pdf([['Documents are not accepted.']]), 'needs_review')]:
        response = client.post(f"/sources/{source['id']}/compare", files={'file': (filename, content, 'application/pdf')})
        assert response.json()[0]['status'] == expected
        assert {row['status'] for row in client.get('/requirements').json()} == {expected}
    assert len(client.get('/changes').json()) == 2
    assert client.get(f"/applications/{second['id']}/plans").json()[0]['timing']['status'] == 'uncertain'


def test_correcting_records_reopens_review_and_updates_timing(make_pdf, tmp_path):
    client = TestClient(create_app(tmp_path / 'edit.db'))
    app_data = {'name': 'Example', 'organization': 'Office', 'deadline': '2035-07-20', 'timezone': 'UTC'}
    app = client.post('/applications', json=app_data).json()
    source = client.post('/sources', files={'file': ('original.pdf', make_pdf([['Documents are accepted.']]), 'application/pdf')}).json()
    evidence = client.post(f"/sources/{source['id']}/evidence", json={'sentence': 'Documents are accepted.'}).json()
    requirement = client.post('/requirements', json={'application_id': app['id'], 'evidence_id': evidence['evidence_id'], 'description': evidence['sentence']}).json()
    rid, aid = requirement['id'], app['id']
    client.patch(f'/requirements/{rid}', json={'status': 'confirmed', 'reviewed_by_user': True})
    assert client.put(f'/requirements/{rid}', json={'description': 'Corrected condition'}).json()['status'] == 'needs_review'
    assert client.put(f'/requirements/{rid}/applications/{aid}', json={'application_id': aid, 'fallback_prep_days': 5, 'application_days': 1}).status_code == 200
    app_data['deadline'] = '2035-07-25'
    assert client.put(f'/applications/{aid}', json=app_data).status_code == 200
    plan = client.get(f'/applications/{aid}/plans?today=2035-07-01').json()[0]
    assert plan['requirement'] == 'Corrected condition'
    assert plan['timing']['date'] == '2035-07-19'
    assert client.put(f'/requirements/{rid}/applications/{aid}', json={'application_id': aid, 'fallback_prep_days': -1}).status_code == 422


def test_changed_notice_reports_old_new_and_all_affected_requirements(make_pdf, tmp_path):
    client = TestClient(create_app(tmp_path / 'changed-notice.db'))
    def application(name):
        return client.post('/applications', json={'name':name,'organization':'Fictional office','deadline':'2035-07-20','timezone':'UTC'}).json()['id']
    first, second = application('First application'), application('Second application')
    original = make_pdf([['Applicants must submit a transcript.', 'Applicants must provide identity proof.']])
    source = client.post('/sources', files={'file':('changed-notice-original.pdf',original,'application/pdf')}).json()
    saved = []
    for sentence in ['Applicants must submit a transcript.', 'Applicants must provide identity proof.']:
        response = client.post(f"/sources/{source['id']}/reviewed-requirements", json={'application_id':first,'sentence':sentence,'description':sentence,'reviewed_by_user':True})
        assert response.status_code == 201
        saved.append(response.json())
    assert client.post(f"/requirements/{saved[0]['id']}/applications", json={'application_id':second}).status_code == 201
    updated = make_pdf([['Applicants must submit a consolidated transcript.', 'Applicants must provide identity proof.']])
    assert client.post(f"/sources/{source['id']}/compare", files={'file':('changed-notice-updated.pdf',updated,'application/pdf')}).status_code == 200
    changes = client.get('/changes').json()
    changed = next(row for row in changes if row['status'] == 'needs_review')
    assert changed['old_text'] == 'Applicants must submit a transcript.'
    assert changed['new_text'] == 'Applicants must submit a consolidated transcript.'
    assert {item['application_name'] for item in changed['requirements']} == {'First application','Second application'}
    assert {item['id'] for item in changed['requirements']} == {saved[0]['id']}
    unchanged = next(row for row in changes if row['status'] == 'current')
    assert unchanged['old_text'] == unchanged['new_text'] == 'Applicants must provide identity proof.'
    requirements = client.get('/requirements').json()
    assert all(r['status']=='needs_review' for r in requirements if r['id']==saved[0]['id'])
    assert next(r for r in requirements if r['id']==saved[1]['id'])['status'] == 'confirmed'
    plan = client.get(f'/applications/{second}/plans').json()[0]
    assert next(o for o in plan['options'] if o['condition']=='unknown')['active']


def test_shared_review_updates_both_applications_and_preserves_other_requirement(make_pdf, tmp_path):
    client = TestClient(create_app(tmp_path / 'review-shared.db'))
    ids = [client.post('/applications', json={'name':name,'organization':'Demo','deadline':'2035-07-20','timezone':'UTC'}).json()['id'] for name in ['Demo A','Demo B']]
    original = ['Applicants must submit a transcript.', 'Applicants must provide identity proof.']
    source = client.post('/sources', files={'file':('review-demo.pdf',make_pdf([original]),'application/pdf')}).json()
    saved = [client.post(f"/sources/{source['id']}/reviewed-requirements", json={'application_id':ids[0],'sentence':sentence,'description':sentence,'reviewed_by_user':True}).json() for sentence in original]
    client.post(f"/requirements/{saved[0]['id']}/applications", json={'application_id':ids[1]})
    updated = make_pdf([['Applicants must submit a consolidated transcript.', original[1]]])
    client.post(f"/sources/{source['id']}/compare", files={'file':('updated.pdf',updated,'application/pdf')})
    def verify(status, condition):
        rows = client.get('/requirements').json()
        shared = [r for r in rows if r['id']==saved[0]['id']]
        assert len(shared)==2 and {r['application_id'] for r in shared}==set(ids)
        assert all(r['status']==status for r in shared)
        assert next(r for r in rows if r['id']==saved[1]['id'])['status']=='confirmed'
        for aid in ids:
            plan = next(p for p in client.get(f'/applications/{aid}/plans').json() if p['requirement_id']==saved[0]['id'])
            assert plan['status']==status
            assert [o['condition'] for o in plan['options'] if o['active']]==[condition]
    verify('needs_review', 'unknown')
    assert client.patch(f"/requirements/{saved[0]['id']}", json={'status':'confirmed','reviewed_by_user':False}).status_code==400
    verify('needs_review','unknown')
    for status, condition in [('confirmed','accepted'),('rejected','rejected'),('unknown','unknown')]:
        assert client.patch(f"/requirements/{saved[0]['id']}", json={'status':status,'reviewed_by_user':True}).status_code==200
        verify(status,condition)


def test_bundled_frontend_and_api_share_one_origin(tmp_path):
    client = TestClient(create_app(tmp_path / 'bundled.db'))
    assert client.get('/api/health').json() == {'status':'ok'}
    assert client.get('/api/applications').json() == []
    assert client.get('/api/not-a-route').status_code == 404
    from pathlib import Path
    if (Path(__file__).resolve().parents[2] / 'frontend/dist/index.html').exists():
        for route in ['/', '/dashboard', '/legacy.html']:
            response = client.get(route)
            assert response.status_code == 200
            assert 'text/html' in response.headers['content-type']


def test_remove_plan_is_reversible_and_does_not_unlink_shared_requirement(make_pdf, tmp_path):
    client=TestClient(create_app(tmp_path/'hide-plan.db'))
    apps=[client.post('/applications',json={'name':n,'organization':'Demo','deadline':'2035-01-01','timezone':'UTC'}).json()['id'] for n in ['A','B']]
    source=client.post('/sources',files={'file':('notice.pdf',make_pdf([['A transcript is required.']]),'application/pdf')}).json()
    requirement=client.post(f"/sources/{source['id']}/reviewed-requirements",json={'application_id':apps[0],'sentence':'A transcript is required.','description':'Transcript','reviewed_by_user':True}).json()['id']
    client.post(f'/requirements/{requirement}/applications',json={'application_id':apps[1]})
    assert client.delete(f'/applications/{apps[0]}/plans/{requirement}').status_code==200
    assert client.get(f'/applications/{apps[0]}/plans').json()==[]
    assert len(client.get(f'/applications/{apps[1]}/plans').json())==1
    assert len([r for r in client.get('/requirements').json() if r['id']==requirement])==2
    client.post(f'/applications/{apps[0]}/plans/restore')
    assert len(client.get(f'/applications/{apps[0]}/plans').json())==1
