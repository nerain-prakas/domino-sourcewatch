from app.services.document_processor import extract_notice
from app.services.search_notices import SearchResults


def test_webpage_extracts_visible_paragraphs_and_ignores_scripts():
    data = b'<html><head><style>hide</style><script>must submit password</script></head><body><nav>menu</nav><article><h1>Scholarship</h1><p>Applicants must submit a transcript.</p></article></body></html>'
    text = ' '.join(part.text for part in extract_notice(data).paragraphs)
    assert 'Applicants must submit a transcript.' in text
    assert 'password' not in text and 'menu' not in text


def test_image_uses_ocr(monkeypatch):
    import pymupdf as fitz
    from app.services import document_processor
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), 'Applicants must submit a transcript.')
    image = page.get_pixmap().tobytes('png')
    doc.close()
    monkeypatch.setattr(document_processor, '_ocr', lambda _: 'Applicants must submit a transcript.')
    assert extract_notice(image).paragraphs[0].text == 'Applicants must submit a transcript.'


def test_search_parser_keeps_real_source_link():
    parser = SearchResults()
    parser.feed('<h2><a href="https://example.org/notice">Official notice</a></h2>')
    assert parser.results == [{'url': 'https://example.org/notice', 'title': 'Official notice'}]


def test_discovery_returns_unverified_links_and_allows_user_confirmation(tmp_path, monkeypatch):
    from app.api import planning
    from app.main import create_app
    from fastapi.testclient import TestClient
    monkeypatch.setattr(planning, 'search_notices', lambda organization, name: [{'title':'Example scholarship', 'url':'https://example.org/notice'}])
    monkeypatch.setattr(planning, 'select_candidates', lambda results: ('test-model', {0:'Possibly relevant'}))
    client = TestClient(create_app(tmp_path / 'discovery.db'))
    app = client.post('/applications', json={'name':'Scholarship','organization':'Example','deadline':'2035-01-01','timezone':'UTC'}).json()
    response = client.get(f"/applications/{app['id']}/discover-sources")
    assert response.status_code == 200
    assert response.json()['results'][0]['ai_suggested'] is True
    assert client.get('/requirements').json() == []


def test_embedded_notice_image_is_ocr_read_and_included_in_change_hash(monkeypatch):
    from app.services import linked_notice
    from app.services.document_processor import ExtractedDocument, Paragraph
    html = b'<html><body><p>Last date February 25.</p><img src="/notice.png" width="800" height="795"><img src="/logo.png" width="100" height="100"></body></html>'
    payload = {'image': b'first-image'}
    def fetch(url):
        return html if url.endswith('/page') else payload['image']
    original = linked_notice.extract_notice
    monkeypatch.setattr(linked_notice, 'extract_notice', lambda data: ExtractedDocument([Paragraph('Applicants must submit '+data.decode(), 1)]) if data in (b'first-image', b'changed-image') else original(data))
    first, document, images = linked_notice.read_linked_notice('https://example.org/page', fetch)
    assert images == ['https://example.org/notice.png']
    assert any('Applicants must submit' in part.text for part in document.paragraphs)
    payload['image'] = b'changed-image'
    second, _, _ = linked_notice.read_linked_notice('https://example.org/page', fetch)
    assert first != second
