from io import BytesIO

import pytest

from pypdf import PdfWriter

from app.core.exceptions import InvalidRequestError
from app.retrieval.document_loader import DocumentLoader


@pytest.fixture
def loader():
    return DocumentLoader()


def test_load_text(loader):
    pages = loader.load(
        "report.txt",
        b"NeuroRoute document intelligence"
    )

    assert len(pages) == 1

    assert pages[0].text == (
        "NeuroRoute document intelligence"
    )


def test_utf8_text(loader):
    pages = loader.load(
        "report.txt",
        "Machine learning — AI".encode(
            "utf-8"
        )
    )

    assert "Machine learning" in pages[0].text


def test_unsupported_extension(loader):
    with pytest.raises(InvalidRequestError):
        loader.load(
            "malicious.exe",
            b"test"
        )


def test_empty_document(loader):
    with pytest.raises(InvalidRequestError):
        loader.load(
            "empty.txt",
            b""
        )


def test_whitespace_document(loader):
    with pytest.raises(InvalidRequestError):
        loader.load(
            "empty.txt",
            b"   \n"
        )


def test_invalid_pdf_signature(loader):
    with pytest.raises(InvalidRequestError):
        loader.load(
            "report.pdf",
            b"not a pdf"
        )


def test_invalid_text_encoding(loader):
    with pytest.raises(InvalidRequestError):
        loader.load(
            "report.txt",
            b"\xff\xfe\xff"
        )


def test_file_size_limit(loader):
    with pytest.raises(InvalidRequestError):
        loader.validate(
            "report.txt",
            b"x" * (
                loader.MAX_FILE_SIZE + 1
            )
        )


def test_pdf_without_text_rejected(loader):
    writer = PdfWriter()

    writer.add_blank_page(
        width=200,
        height=200
    )

    buffer = BytesIO()

    writer.write(buffer)

    with pytest.raises(InvalidRequestError):
        loader.load(
            "blank.pdf",
            buffer.getvalue()
        )