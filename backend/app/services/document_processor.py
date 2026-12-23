import re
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
