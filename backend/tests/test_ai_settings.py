import json
import httpx
import pytest
from fastapi.testclient import TestClient
from app.main import create_app
from app.services import ai_settings, ai_extraction

@pytest.fixture
def settings_client(tmp_path, monkeypatch):
    monkeypatch.setattr(ai_settings,'SETTINGS_PATH',tmp_path/'local-settings.json')
    return TestClient(create_app(tmp_path/'settings.db'))


def test_settings_key_stays_local_and_endpoint_change_does_not_reuse_key(settings_client):
    client=settings_client
    assert client.get('/settings').status_code==200
    body={'provider':'openai','endpoint':'https://example.org/v1','model':'test-model','api_key':'private-test-key','remote_confirmed':False}
    assert client.put('/api/settings',json=body).status_code==422
    body['remote_confirmed']=True
    saved=client.put('/api/settings',json=body)
    assert saved.status_code==200 and saved.json()['has_api_key']
    assert 'private-test-key' not in saved.text and 'private-test-key' not in client.get('/api/settings').text
    body['api_key']=''
    client.put('/api/settings',json=body)
    assert ai_settings.load_settings()['api_key']=='private-test-key'
    body['endpoint']='https://another.example.org/v1'
    client.put('/api/settings',json=body)
    assert not ai_settings.load_settings()['api_key']

@pytest.mark.parametrize('provider',['ollama','openai'])
def test_extraction_uses_saved_endpoint_model_and_correct_api(provider,settings_client,monkeypatch):
    settings_client.put('/api/settings',json={'provider':provider,'endpoint':'http://127.0.0.1:12345/v1','model':'chosen-model','api_key':'test-key'})
    def handle(request):
        assert request.headers['authorization']=='Bearer test-key'
        data=json.loads(request.content)
        assert data['model']=='chosen-model'
        result=json.dumps({'requirements':[{'id':0,'description':'Transcript required'}]})
        if provider=='ollama':
            assert request.url.path=='/v1/api/generate'
            return httpx.Response(200,json={'response':result})
        assert request.url.path=='/v1/chat/completions'
        return httpx.Response(200,json={'choices':[{'message':{'content':result}}]})
    original=httpx.Client
    monkeypatch.setattr(ai_extraction.httpx,'Client',lambda **kwargs: original(**kwargs,transport=httpx.MockTransport(handle)))
    model, selected=ai_extraction.select_candidates([{'sentence':'Submit a transcript.','context':'Submit a transcript.'}])
    assert model=='chosen-model' and selected=={0:'Transcript required'}
