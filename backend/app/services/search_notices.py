import base64
import re
from html.parser import HTMLParser
from urllib.parse import parse_qs, quote_plus, urlsplit

from app.services.public_source import fetch_public_pdf

class SearchResults(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.heading = False
        self.url = None
        self.parts = []
        self.results = []

    def handle_starttag(self, tag, attrs):
        if tag == 'h2':
            self.heading = True
        if self.heading and tag == 'a':
            self.url = dict(attrs).get('href')
            self.parts = []

    def handle_data(self, data):
        if self.heading and self.url:
            self.parts.append(data)

    def handle_endtag(self, tag):
        if tag == 'a' and self.heading and self.url:
            url = self.url
            if urlsplit(url).hostname in {'www.bing.com', 'bing.com'}:
                encoded = parse_qs(urlsplit(url).query).get('u', [''])[0]
                if encoded.startswith('a1'):
                    try:
                        data = encoded[2:]
                        url = base64.urlsafe_b64decode(data + '=' * (-len(data) % 4)).decode('utf-8')
                    except (ValueError, UnicodeError):
                        url = ''
            title = ' '.join(''.join(self.parts).split())
            if url.startswith('https://') and title and not any(item['url'] == url for item in self.results):
                self.results.append({'url': url, 'title': title})
            self.url = None
        if tag == 'h2':
            self.heading = False


def search_notices(organization, name):
    query = quote_plus(f'{organization} {name} official application requirements notice')
    content = fetch_public_pdf('https://www.bing.com/search?q=' + query)
    parser = SearchResults()
    parser.feed(content.decode('utf-8', errors='replace'))
    terms = {word.casefold() for word in re.findall(r"[A-Za-z0-9]+", f"{organization} {name}") if len(word) > 3 and word.casefold() not in {"university", "college", "application", "scholarship", "requirements", "program"}}
    return [result for result in parser.results if not terms or any(term in (result['title'] + ' ' + result['url']).casefold() for term in terms)][:10]
