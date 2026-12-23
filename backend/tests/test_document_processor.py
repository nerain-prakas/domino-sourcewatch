import pymupdf as fitz
import pytest

from app.services.document_processor import (
    DocumentUnreadableError,
    extract_document,
)


def test_extracts_paragraphs_with_one_based_page_numbers(make_pdf):
    document = extract_document(
        make_pdf(
            [
                ["First paragraph.", "Second paragraph."],
                ["A paragraph on the next page."],
            ]
        )
    )

    assert [(item.page, item.text) for item in document.paragraphs] == [
        (1, "First paragraph."),
        (1, "Second paragraph."),
        (2, "A paragraph on the next page."),
    ]


def test_rejects_corrupt_pdf():
    with pytest.raises(DocumentUnreadableError):
        extract_document(b"not a PDF")


def test_rejects_pdf_without_extractable_text():
    document = fitz.open()
    document.new_page()
    pdf_bytes = document.tobytes()
    document.close()

    with pytest.raises(DocumentUnreadableError):
        extract_document(pdf_bytes)


def test_rejects_encrypted_pdf(tmp_path):
    document = fitz.open()
    page = document.new_page()
    page.insert_text((72, 72), "Fictional notice text.")
    encrypted_path = tmp_path / "encrypted.pdf"
    document.save(
        encrypted_path,
        encryption=fitz.PDF_ENCRYPT_AES_256,
        owner_pw="owner",
        user_pw="user",
    )
    document.close()

    with pytest.raises(DocumentUnreadableError):
        extract_document(encrypted_path.read_bytes())
