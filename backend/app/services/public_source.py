"""Retrieve public HTTPS links without allowing access to local networks."""
import http.client
import ipaddress
import socket
from urllib.parse import urljoin, urlsplit

MAX_BYTES = 15 * 1024 * 1024


class SourceFetchError(ValueError):
    pass


class PinnedHTTPSConnection(http.client.HTTPSConnection):
    def __init__(self, host, address):
        super().__init__(host, port=443, timeout=15)
        self.address = address

    def connect(self):
        sock = socket.create_connection((self.address, 443), self.timeout)
        try:
            self.sock = self._context.wrap_socket(sock, server_hostname=self.host)
        except Exception:
            sock.close()
            raise


def fetch_public_pdf(url):
    for _ in range(4):
        parts = urlsplit(url)
        if parts.scheme != 'https' or not parts.hostname or parts.username or parts.password:
            raise SourceFetchError('Enter a public HTTPS link without credentials.')
        try:
            if parts.port not in (None, 443):
                raise SourceFetchError('Only HTTPS on port 443 is supported.')
            addresses = {entry[4][0] for entry in socket.getaddrinfo(parts.hostname, 443, type=socket.SOCK_STREAM)}
            if not addresses or any(not ipaddress.ip_address(ip).is_global for ip in addresses):
                raise SourceFetchError('The link must resolve only to public internet addresses.')
            connection = PinnedHTTPSConnection(parts.hostname, sorted(addresses)[0])
            try:
                path = (parts.path or '/') + (('?' + parts.query) if parts.query else '')
                connection.request('GET', path, headers={'User-Agent':'DominoSourceWatch/1.0', 'Accept':'text/html,application/pdf,image/*'})
                response = connection.getresponse()
                if response.status in (301, 302, 303, 307, 308):
                    location = response.getheader('Location')
                    if not location:
                        raise SourceFetchError('Redirect has no destination.')
                    url = urljoin(url, location)
                    continue
                if response.status != 200:
                    raise SourceFetchError(f'The notice returned HTTP {response.status}.')
                content = response.read(MAX_BYTES + 1)
                if len(content) > MAX_BYTES:
                    raise SourceFetchError('The notice is larger than 15 MB.')
                return content
            finally:
                connection.close()
        except SourceFetchError:
            raise
        except (OSError, ValueError, http.client.HTTPException) as exc:
            raise SourceFetchError('The notice could not be downloaded securely.') from exc
    raise SourceFetchError('The notice redirected too many times.')
