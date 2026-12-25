"""Run a fictional changed-notice scenario against the local app."""
import argparse
import httpx
import pymupdf as fitz


def pdf(paragraphs):
    document = fitz.open()
    page = document.new_page()
    for index, text in enumerate(paragraphs):
        page.insert_text((72, 72 + index * 70), text, fontsize=11)
    content = document.tobytes()
    document.close()
    return content


def run(url='http://127.0.0.1:8765'):
    with httpx.Client(base_url=url.rstrip('/') + '/api', timeout=30, trust_env=False) as client:
        def post(path, **kwargs):
            response = client.post(path, **kwargs)
            response.raise_for_status()
            return response.json()
        application_ids = []
        existing = client.get('/applications').json()
        for name in ['Changed notice demo', 'Shared requirement demo']:
            application = next((a for a in existing if a['name'] == name), None)
            if application is None:
                application = post('/applications', json={'name':name,'organization':'Fictional demo office','deadline':'2035-07-20','timezone':'UTC'})
            application_ids.append(application['id'])
        original = ['Applicants must submit a transcript.', 'Applicants must provide identity proof.']
        updated = ['Applicants must submit a consolidated transcript.', original[1]]
        source = post('/sources', files={'file':('Changed notice demo - original.pdf',pdf(original),'application/pdf')})
        requirements = [post(f"/sources/{source['id']}/reviewed-requirements", json={'application_id':application_ids[0],'sentence':text,'description':text,'reviewed_by_user':True}) for text in original]
        post(f"/requirements/{requirements[0]['id']}/applications", json={'application_id':application_ids[1]})
        post(f"/sources/{source['id']}/compare", files={'file':('changed.pdf',pdf(updated),'application/pdf')})
        events = [event for event in client.get('/changes').json() if event['source_id']==source['id']]
        changed = next(event for event in events if event['status']=='needs_review')
        assert changed['old_text']==original[0] and changed['new_text']==updated[0]
        assert len(changed['requirements'])==2
        assert next(e for e in events if e['status']=='current')['new_text']==original[1]
        print('PASS: changed notice tested through the local frontend proxy.')
        print('Select: Changed notice demo - original.pdf')
        print('Changed requirement: transcript -> consolidated transcript; affected applications: 2')
        print('Unchanged requirement: identity proof')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', default='http://127.0.0.1:8765')
    run(parser.parse_args().url)
