"""Read linked notices, including large images embedded in an HTML page."""
import hashlib
import re
from html.parser import HTMLParser
from urllib.parse import urljoin
from app.services.document_processor import extract_notice, ExtractedDocument, Paragraph, DocumentUnreadableError

class NoticeImages(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []
    def handle_starttag(self, tag, attrs):
        if tag != 'img': return
        attrs = dict(attrs)
        try:
            large = int(attrs.get('width', '0')) >= 300 and int(attrs.get('height', '0')) >= 300
        except ValueError:
            large = False
        if large:
            url = attrs.get('data-src') or attrs.get('src')
            if url and url not in self.urls: self.urls.append(url)


def read_linked_notice(url, fetcher):
    content = fetcher(url)
    html = b'<html' in content[:4096].lower() or b'<!doctype html' in content[:4096].lower()
    if not html:
        return hashlib.sha256(content).hexdigest(), extract_notice(content), []
    parser = NoticeImages()
    parser.feed(content.decode('utf-8', errors='replace'))
    try:
        document = extract_notice(content)
    except DocumentUnreadableError:
        if not parser.urls: raise
        document = ExtractedDocument([])
    if len(parser.urls) > 8:
        raise DocumentUnreadableError('This page has too many large images. Paste the direct notice-image link instead.')
    paragraphs = [part for part in document.paragraphs if not parser.urls or re.search(r"deadline|last date|recruitment|vacanc|application.{0,40}(clos|submit)|qualification", part.text, re.I)]
    images = []
    for index, relative in enumerate(parser.urls, 2):
        image_url = urljoin(url, relative)
        image = fetcher(image_url)
        image_document = extract_notice(image)
        paragraphs.extend(Paragraph(part.text, index) for part in image_document.paragraphs)
        images.append(image_url)
    # Ignore changing analytics markup, but include image OCR text in change detection.
    canonical = '\n'.join(f'{part.page}:{part.text}' for part in paragraphs)
    return hashlib.sha256(canonical.encode()).hexdigest(), ExtractedDocument(paragraphs), images
