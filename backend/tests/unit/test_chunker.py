import pytest

from app.retrieval.chunker import TextChunker
from app.retrieval.schemas import DocumentPage


def test_small_text():
    chunker = TextChunker(
        chunk_size=20,
        overlap=5
    )

    assert chunker.split_text(
        "Hello world"
    ) == ["Hello world"]


def test_empty_text():
    chunker = TextChunker()

    assert chunker.split_text("   ") == []


def test_chunk_overlap():
    chunker = TextChunker(
        chunk_size=10,
        overlap=3
    )

    chunks = chunker.split_text(
        "abcdefghijklmnopqrstuvwxyz"
    )

    assert chunks[0][-3:] == chunks[1][:3]


def test_chunk_size_limit():
    chunker = TextChunker(
        chunk_size=50,
        overlap=10
    )

    chunks = chunker.split_text(
        "NeuroRoute document retrieval " * 50
    )

    assert all(
        len(chunk) <= 50
        for chunk in chunks
    )


def test_page_metadata():
    chunker = TextChunker()

    chunks = chunker.chunk_document(
        document_id="doc-1",
        filename="report.txt",
        pages=[
            DocumentPage(
                page_number=1,
                text="First page"
            ),
            DocumentPage(
                page_number=2,
                text="Second page"
            )
        ]
    )

    assert len(chunks) == 2
    assert chunks[0].page_number == 1
    assert chunks[1].page_number == 2

    assert chunks[0].chunk_id != (
        chunks[1].chunk_id
    )


@pytest.mark.parametrize(
    "chunk_size,overlap",
    [
        (0, 0),
        (10, -1),
        (10, 10)
    ]
)
def test_invalid_configuration(
    chunk_size,
    overlap
):

    with pytest.raises(ValueError):

        TextChunker(
            chunk_size=chunk_size,
            overlap=overlap
        )