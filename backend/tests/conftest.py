import pymupdf as fitz
import pytest


@pytest.fixture
def make_pdf():
    def build(pages):
        document = fitz.open()
        for paragraphs in pages:
            page = document.new_page()
            y = 72
            for paragraph in paragraphs:
                page.insert_textbox(
                    fitz.Rect(72, y, 520, y + 80),
                    paragraph,
                    fontsize=11,
                )
                y += 100
        pdf_bytes = document.tobytes()
        document.close()
        return pdf_bytes

    return build


@pytest.fixture
def client(tmp_path):
    from fastapi.testclient import TestClient
    from app.main import create_app
    from app.seed import seed_data

    app = create_app(tmp_path / "planning.db")
    seed_data(app.state.db_path)
    with TestClient(app) as test_client:
        yield test_client
