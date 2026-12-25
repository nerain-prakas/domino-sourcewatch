import pytest
from app.services import public_source


def test_rejects_private_addresses_and_non_https(monkeypatch):
    monkeypatch.setattr(public_source.socket, 'getaddrinfo', lambda *args, **kwargs: [(None, None, None, None, ('127.0.0.1', 443))])
    with pytest.raises(public_source.SourceFetchError):
        public_source.fetch_public_pdf('https://example.com/private.pdf')
    with pytest.raises(public_source.SourceFetchError):
        public_source.fetch_public_pdf('http://example.com/notice.pdf')


def test_redirect_rechecks_destination(monkeypatch):
    def resolve(host, *args, **kwargs):
        return [(None, None, None, None, ('93.184.216.34' if host == 'example.com' else '127.0.0.1', 443))]
    class Response:
        status = 302
        def getheader(self, name): return 'https://internal.example/private'
    class Connection:
        def __init__(self, *args): pass
        def request(self, *args, **kwargs): pass
        def getresponse(self): return Response()
        def close(self): pass
    monkeypatch.setattr(public_source.socket, 'getaddrinfo', resolve)
    monkeypatch.setattr(public_source, 'PinnedHTTPSConnection', Connection)
    with pytest.raises(public_source.SourceFetchError, match='public'):
        public_source.fetch_public_pdf('https://example.com/notice.pdf')
