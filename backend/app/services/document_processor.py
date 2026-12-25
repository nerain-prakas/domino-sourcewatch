import re
import os
import shutil
import subprocess
from html.parser import HTMLParser
from dataclasses import dataclass

import pymupdf as fitz


class DocumentUnreadableError(ValueError):
    """Raised when a PDF cannot provide readable text."""


@dataclass(frozen=True)
class Paragraph:
    text: str
    page: int


@dataclass(frozen=True)
class ExtractedDocument:
    paragraphs: list[Paragraph]


def document_to_dict(document: ExtractedDocument) -> dict[str, list[dict[str, object]]]:
    pages: dict[int, list[str]] = {}
    for paragraph in document.paragraphs:
        pages.setdefault(paragraph.page, []).append(paragraph.text)
    return {
        "pages": [
            {"page": page_number, "paragraphs": page_paragraphs}
            for page_number, page_paragraphs in pages.items()
        ]
    }


def normalize_text(text: str) -> str:
    text = re.sub(r"(?<=\w)-[ \t]*\r?\n[ \t]*(?=\w)", "", text)
    return " ".join(text.split())


def extract_document(pdf_bytes: bytes) -> ExtractedDocument:
    if not pdf_bytes:
        raise DocumentUnreadableError("The uploaded PDF is empty.")

    try:
        pdf = fitz.open(stream=pdf_bytes, filetype="pdf")
    except (fitz.FileDataError, RuntimeError, ValueError) as exc:
        raise DocumentUnreadableError("The uploaded PDF is corrupt or invalid.") from exc

    paragraphs: list[Paragraph] = []
    try:
        if pdf.is_encrypted:
            raise DocumentUnreadableError("The uploaded PDF is encrypted.")

        for page_number, page in enumerate(pdf, start=1):
            for block in page.get_text("blocks", sort=True):
                if len(block) > 6 and block[6] != 0:
                    continue
                for text in re.split(r"\n\s*\n", block[4].strip()):
                    normalized = normalize_text(text)
                    if normalized:
                        paragraphs.append(Paragraph(normalized, page_number))
    except (fitz.FileDataError, RuntimeError, ValueError) as exc:
        if isinstance(exc, DocumentUnreadableError):
            raise
        raise DocumentUnreadableError("The uploaded PDF could not be read.") from exc
    finally:
        pdf.close()

    if not paragraphs:
        raise DocumentUnreadableError("The uploaded PDF contains no extractable text.")

    return ExtractedDocument(paragraphs=paragraphs)


class WebText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.skip = 0
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style", "nav", "footer", "header", "noscript", "svg"}:
            self.skip += 1
        elif not self.skip and tag in {"p", "div", "li", "h1", "h2", "h3", "h4", "br", "tr", "section", "article"}:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in {"script", "style", "nav", "footer", "header", "noscript", "svg"} and self.skip:
            self.skip -= 1
        elif not self.skip and tag in {"p", "div", "li", "h1", "h2", "h3", "h4", "tr", "section", "article"}:
            self.parts.append("\n")

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


def _ocr(png):
    executable = shutil.which("tesseract") or (r"C:\Program Files\Tesseract-OCR\tesseract.exe" if os.path.isfile(r"C:\Program Files\Tesseract-OCR\tesseract.exe") else None)
    if not executable:
        raise DocumentUnreadableError("OCR is unavailable: install Tesseract to read image notices.")
    try:
        result = subprocess.run([executable, "stdin", "stdout", "-l", "eng"], input=png, capture_output=True, timeout=45, check=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except (OSError, subprocess.SubprocessError) as exc:
        raise DocumentUnreadableError("OCR could not read the image notice.") from exc
    return result.stdout.decode("utf-8", errors="replace")


def extract_notice(data: bytes) -> ExtractedDocument:
    """Extract PDF, image, or static HTML into source paragraphs."""
    if data.lstrip().startswith(b'%PDF-'):
        try:
            pdf = fitz.open(stream=data, filetype="pdf")
            paragraphs = []
            ocr_pages = 0
            try:
                if pdf.is_encrypted or len(pdf) > 50:
                    raise DocumentUnreadableError("The PDF is encrypted or exceeds 50 pages.")
                for page_no, page in enumerate(pdf, 1):
                    blocks = [block[4].strip() for block in page.get_text("blocks", sort=True) if len(block) > 6 and block[6] == 0 and block[4].strip()]
                    text = "\n\n".join(blocks)
                    if not text or page.get_images():
                        ocr_pages += 1
                        if ocr_pages > 20:
                            raise DocumentUnreadableError("The notice exceeds the 20-page OCR limit.")
                        pix = page.get_pixmap(matrix=fitz.Matrix(1.5, 1.5), alpha=False)
                        scanned_text = _ocr(pix.tobytes("png"))
                        if not text:
                            text = scanned_text
                        elif normalize_text(scanned_text) and normalize_text(scanned_text) not in normalize_text(text):
                            text += "\n\n" + scanned_text
                    for part in re.split(r"\n\s*\n", text):
                        if normalize_text(part):
                            paragraphs.append(Paragraph(normalize_text(part), page_no))
            finally:
                pdf.close()
            if not paragraphs:
                raise DocumentUnreadableError("The notice has no readable text.")
            return ExtractedDocument(paragraphs)
        except (fitz.FileDataError, RuntimeError, ValueError) as exc:
            if isinstance(exc, DocumentUnreadableError):
                raise
            raise DocumentUnreadableError("The PDF could not be read.") from exc
    if data.startswith((b'\x89PNG\r\n\x1a\n', b'\xff\xd8\xff', b'GIF87a', b'GIF89a', b'RIFF')):
        try:
            image = fitz.Pixmap(data)
            if image.width * image.height > 25000000:
                raise DocumentUnreadableError("The image is too large for OCR.")
            text = _ocr(image.tobytes("png"))
            parts = [Paragraph(normalize_text(x), 1) for x in re.split(r"\n\s*\n", text) if normalize_text(x)]
            if not parts:
                raise DocumentUnreadableError("The image has no readable text.")
            return ExtractedDocument(parts)
        except (RuntimeError, ValueError) as exc:
            if isinstance(exc, DocumentUnreadableError): raise
            raise DocumentUnreadableError("The image could not be read.") from exc
    if b'<html' in data[:4096].lower() or b'<!doctype html' in data[:4096].lower():
        parser = WebText()
        parser.feed(data.decode('utf-8-sig', errors='replace'))
        paragraphs = [Paragraph(normalize_text(line), 1) for line in ''.join(parser.parts).splitlines() if normalize_text(line)]
        if not paragraphs:
            raise DocumentUnreadableError("The webpage has no readable text; it may require JavaScript or sign-in.")
        return ExtractedDocument(paragraphs)
    raise DocumentUnreadableError("Unsupported notice format. Use a PDF, image, or HTML webpage.")
