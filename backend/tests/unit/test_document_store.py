from uuid import uuid4

import pytest

from app.core.exceptions import InvalidRequestError

from app.retrieval.document_store import DocumentStore

from app.retrieval.schemas import (
    DocumentChunk,
    DocumentRecord
)


@pytest.fixture
def store(tmp_path):
    return DocumentStore(
        directory=tmp_path
    )


@pytest.fixture
def document():
    document_id = str(uuid4())

    record = DocumentRecord(
        document_id=document_id,
        filename="report.txt",
        content_type="text/plain",
        size_bytes=100,
        sha256="abc123",
        page_count=1,
        chunk_count=1,
        created_at="2026-12-01T00:00:00+00:00"
    )

    chunks = [
        DocumentChunk(
            chunk_id=f"{document_id}:0",
            document_id=document_id,
            filename="report.txt",
            page_number=1,
            chunk_index=0,
            text="NeuroRoute supports dynamic routing."
        )
    ]

    return record, chunks


def test_save_and_read(store, document):
    record, chunks = document

    store.save(record, chunks)

    saved_record, saved_chunks = store.read(
        record.document_id
    )

    assert saved_record == record
    assert saved_chunks == chunks


def test_persistent_reload(
    store,
    document
):
    record, chunks = document

    store.save(record, chunks)

    another = DocumentStore(
        directory=store.directory
    )

    saved, _ = another.read(
        record.document_id
    )

    assert saved == record


def test_list_documents(store, document):
    record, chunks = document

    store.save(record, chunks)

    assert store.list_documents() == [record]


def test_duplicate_hash_lookup(
    store,
    document
):
    record, chunks = document

    store.save(record, chunks)

    assert store.find_by_hash(
        record.sha256
    ) == record


def test_unknown_document(store):
    with pytest.raises(InvalidRequestError):
        store.read(str(uuid4()))


def test_path_traversal_rejected(store):
    with pytest.raises(InvalidRequestError):
        store.read("../../secret")


def test_empty_document_scope(store):
    with pytest.raises(InvalidRequestError):
        store.get_chunks([])


def test_duplicate_document_ids(
    store,
    document
):
    record, chunks = document

    store.save(record, chunks)

    retrieved = store.get_chunks([
        record.document_id,
        record.document_id
    ])

    assert retrieved == chunks